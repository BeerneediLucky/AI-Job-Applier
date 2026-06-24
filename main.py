"""
🤖 AI Job Applier Bot — Entry Point
Automates job searching and applying across LinkedIn, Naukri & Indeed.
"""

import argparse
import sys
from pathlib import Path

from utils.logger import setup_logger
from core.database import create_tables
from config.prompts import STYLES

logger = setup_logger("main")


def cmd_search(args):
    """Search for matching jobs across portals."""
    from portals.linkedin import LinkedInPortal
    from portals.naukri import NaukriPortal
    from portals.indeed import IndeedPortal
    from ai.resume_parser import parse_resume
    from ai.resume_matcher import ResumeMatcher
    from core.database import insert_job
    from core.deduplicator import is_duplicate

    import yaml

    with open("config/settings.yaml", "r") as f:
        config = yaml.safe_load(f)

    resume_text = parse_resume(config["resume"]["path"])
    matcher = ResumeMatcher()

    portal_map = {
        "linkedin": LinkedInPortal,
        "naukri": NaukriPortal,
        "indeed": IndeedPortal,
    }

    portals_to_search = (
        [args.portal] if args.portal else config["search"]["portals"]
    )

    total_matched = 0

    for portal_name in portals_to_search:
        if portal_name not in portal_map:
            logger.warning(f"Unknown portal: {portal_name}")
            continue

        logger.info(f"🔍 Searching on {portal_name.capitalize()}...")
        portal = portal_map[portal_name]()

        try:
            portal.login()
            for role in config["job_preferences"]["roles"]:
                for location in config["job_preferences"]["locations"]:
                    jobs = portal.search_jobs(role, location)
                    for job in jobs:
                        if is_duplicate(job["url"]):
                            logger.debug(f"Skipping duplicate: {job['title']}")
                            continue

                        score = matcher.compute_match_score(
                            resume_text, job.get("description", "")
                        )
                        job["match_score"] = round(score * 100, 2)

                        if job["match_score"] >= config["search"]["min_match_score"]:
                            insert_job(job)
                            total_matched += 1
                            logger.info(
                                f"✅ [{job['match_score']}%] {job['title']} @ {job['company']}"
                            )
        except Exception as e:
            logger.error(f"Error on {portal_name}: {e}")
        finally:
            portal.logout()

    logger.info(f"\n🎯 Total matched jobs found: {total_matched}")


def cmd_apply(args):
    """Auto-apply to matched jobs."""
    from core.database import get_jobs
    from core.job_tracker import JobTracker, ApplicationStatus
    from portals.linkedin import LinkedInPortal
    from portals.naukri import NaukriPortal
    from portals.indeed import IndeedPortal

    tracker = JobTracker()
    portal_map = {
        "linkedin": LinkedInPortal,
        "naukri": NaukriPortal,
        "indeed": IndeedPortal,
    }

    jobs = get_jobs(status="matched", portal=args.portal)
    logger.info(f"📋 Found {len(jobs)} jobs to apply")

    for job in jobs:
        portal_name = job["portal"]
        if portal_name not in portal_map:
            continue

        if args.review:
            print(f"\n{'='*60}")
            print(f"📌 {job['title']} @ {job['company']}")
            print(f"📍 {job['location']} | 🎯 Match: {job['match_score']}%")
            print(f"🔗 {job['url']}")
            confirm = input("Apply? (y/n/q): ").strip().lower()
            if confirm == "q":
                break
            if confirm != "y":
                continue

        portal = portal_map[portal_name]()
        try:
            portal.login()
            portal.apply(job)
            tracker.track_application(job["id"], portal_name)
            logger.info(f"✅ Applied: {job['title']} @ {job['company']}")
        except Exception as e:
            logger.error(f"❌ Failed to apply: {job['title']} — {e}")
        finally:
            portal.logout()


def cmd_cover_letter(args):
    """Generate AI cover letters."""
    from ai.cover_letter import CoverLetterGenerator
    from ai.resume_parser import parse_resume
    from core.database import get_jobs

    import yaml

    with open("config/settings.yaml", "r") as f:
        config = yaml.safe_load(f)

    resume_text = parse_resume(config["resume"]["path"])
    generator = CoverLetterGenerator()

    if args.job_id:
        jobs = get_jobs(job_id=args.job_id)
    else:
        jobs = get_jobs(status="matched")

    for job in jobs:
        logger.info(f"📝 Generating cover letter for: {job['title']} @ {job['company']}")
        letter = generator.generate_cover_letter(
            resume_text=resume_text,
            job_description=job.get("description", ""),
            company_name=job.get("company", ""),
            job_title=job.get("title", ""),
            style=args.style,
        )
        generator.save_cover_letter(letter, job["id"])
        logger.info(f"✅ Saved cover letter for job ID: {job['id']}")


def cmd_status(args):
    """View application status."""
    from core.job_tracker import JobTracker

    tracker = JobTracker()
    summary = tracker.get_summary()

    print("\n📊 Application Summary")
    print("=" * 40)
    for status, count in summary.items():
        print(f"  {status}: {count}")
    print("=" * 40)


def cmd_export(args):
    """Export applications to CSV."""
    from core.job_tracker import JobTracker

    tracker = JobTracker()
    output_path = tracker.export_to_csv(args.format)
    logger.info(f"📁 Exported to: {output_path}")


def cmd_schedule(args):
    """Start the job scheduler."""
    from core.scheduler import start_scheduler

    logger.info(f"⏰ Starting scheduler — interval: {args.interval}")
    start_scheduler(interval=args.interval, search_func=cmd_search)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="AI Job Applier",
        description="🤖 AI-powered job search & auto-apply bot",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Search command
    search_parser = subparsers.add_parser("search", help="Search for matching jobs")
    search_parser.add_argument(
        "--portal", choices=["linkedin", "naukri", "indeed"], help="Specific portal"
    )

    # Apply command
    apply_parser = subparsers.add_parser("apply", help="Auto-apply to matched jobs")
    apply_parser.add_argument(
        "--review", action="store_true", help="Review before applying"
    )
    apply_parser.add_argument(
        "--auto", action="store_true", help="Apply without review"
    )
    apply_parser.add_argument(
        "--portal", choices=["linkedin", "naukri", "indeed"], help="Specific portal"
    )

    # Cover letter command
    cl_parser = subparsers.add_parser("cover-letter", help="Generate cover letters")
    cl_parser.add_argument("--job-id", type=int, help="Specific job ID")
    cl_parser.add_argument(
        "--style",
        choices=list(STYLES.keys()),
        default="formal",
        help="Cover letter style",
    )

    # Status command
    subparsers.add_parser("status", help="View application status")

    # Export command
    export_parser = subparsers.add_parser("export", help="Export applications")
    export_parser.add_argument(
        "--format", choices=["csv", "excel"], default="csv", help="Export format"
    )

    # Schedule command
    schedule_parser = subparsers.add_parser("schedule", help="Start job scheduler")
    schedule_parser.add_argument(
        "--interval",
        choices=["daily", "12h", "6h"],
        default="daily",
        help="Search interval",
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    # Initialize database
    create_tables()

    # Route to command
    commands = {
        "search": cmd_search,
        "apply": cmd_apply,
        "cover-letter": cmd_cover_letter,
        "status": cmd_status,
        "export": cmd_export,
        "schedule": cmd_schedule,
    }

    try:
        commands[args.command](args)
    except KeyboardInterrupt:
        logger.info("\n👋 Stopped by user")
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()