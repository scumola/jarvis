#!/usr/bin/env python3
"""
Overnight Learning Script for Jarvis

Generates diverse queries to help Jarvis:
1. Build procedural memory (retry strategies)
2. Learn tool capabilities
3. Practice error recovery
4. Build episodic memories
5. Discover edge cases

Usage:
    python scripts/overnight_learning.py --sessions 50 --delay 30
    python scripts/overnight_learning.py --duration 8h --delay 45

Safety:
- Uses read-only operations primarily
- Cleans up test files created
- Configurable delays to avoid overwhelming system
- Can be interrupted with Ctrl+C
"""

import sys
import os
import random
import time
import argparse
import signal
from datetime import datetime, timedelta
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from orchestrator.engine import Orchestrator
import yaml


class LearningScriptRunner:
    """Generates and executes diverse queries for autonomous learning."""

    def __init__(self, config_path: str = 'config/config.yaml'):
        """Initialize with config."""
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        # Disable goals system entirely for learning queries
        # (goals aren't needed for simple learning tasks and can cause prompts)
        if 'goals' not in self.config:
            self.config['goals'] = {}
        self.config['goals']['enabled'] = False
        self.config['goals']['auto_detect'] = False
        self.config['goals']['auto_execute_goals'] = False

        # Disable verification to prevent retries/prompts (we just want raw learning)
        # Learning is about experiencing failures, not fixing them
        if 'verification' not in self.config:
            self.config['verification'] = {}
        self.config['verification']['enabled'] = False

        self.orchestrator = Orchestrator(self.config)
        self.user_id = 1  # System user for learning
        self.session_count = 0
        self.success_count = 0
        self.failure_count = 0
        self.interrupted = False

        # Setup signal handler for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)

    def _signal_handler(self, signum, frame):
        """Handle Ctrl+C gracefully."""
        print("\n\n🛑 Interrupt received. Finishing current query and stopping...")
        self.interrupted = True

    # ==================== Query Templates ====================

    def _file_exploration_queries(self):
        """Queries that explore file system."""
        patterns = [
            "*.py", "*.md", "*.yaml", "*.json", "*.sh", "*.sql",
            "test_*.py", "*config*", "*schema*", "*README*"
        ]

        return [
            f"Find all {random.choice(patterns)} files in the current directory",
            "List all Python files in the memory/ directory",
            "Show me the structure of the tests/ directory",
            "Find files that contain the word 'memory' in their name",
            "List all markdown documentation files",
        ]

    def _code_analysis_queries(self):
        """Queries that analyze code."""
        files = [
            "memory/manager.py", "orchestrator/engine.py", "llm_roles/curator.py",
            "tools/builtin_tools.py", "memory/budget_controller.py"
        ]

        patterns = [
            "def ", "class ", "import ", "TODO", "FIXME", "logger.error"
        ]

        return [
            f"Use grep to find all function definitions in {random.choice(files)}",
            f"Search for '{random.choice(patterns)}' in all Python files",
            "Show me the first 50 lines of memory/manager.py",
            "Count the lines of code in orchestrator/engine.py",
            "Find all TODO comments in the codebase",
            "Use grep to find all class definitions in the llm_roles directory",
        ]

    def _text_processing_queries(self):
        """Queries that process text."""
        return [
            "Count the words in README.md",
            "Show me the last 30 lines of IMPLEMENTATION_SUMMARY.md",
            "Use diff to compare memory/manager.py with itself (should be identical)",
            "Find the word 'budget' in config/config.yaml and show context",
            "Count how many times the word 'memory' appears in README.md",
        ]

    def _research_queries(self):
        """Queries that research topics (safe topics)."""
        topics = [
            "python asyncio best practices",
            "mysql query optimization",
            "vector databases comparison",
            "LLM prompt engineering techniques",
            "pytest fixtures tutorial",
            "git workflow strategies",
            "REST API design principles",
            "chromadb performance tuning",
        ]

        return [
            f"Research: {random.choice(topics)}",
            "Get the latest technology news headlines",
            "What's in the news today about AI and machine learning?",
            "Search for recent articles about Python 3.12 features",
        ]

    def _pattern_finding_queries(self):
        """Queries that find patterns in code."""
        return [
            "Find all files that import 'logging' module",
            "Search for SQL query strings in the codebase",
            "Find all functions that take a 'user_id' parameter",
            "Look for error handling patterns (try/except blocks) in Python files",
            "Find all configuration file references in the code",
        ]

    def _comparative_queries(self):
        """Queries that compare things."""
        return [
            "What's the difference between memory/manager.py and memory/metadata_store.py?",
            "Compare the structure of tests/test_budget_controller.py vs tests/test_context_budgeting_integration.py",
            "How many more lines does orchestrator/engine.py have compared to llm_roles/persona.py?",
        ]

    def _intentionally_challenging_queries(self):
        """Queries designed to trigger edge cases and learning."""
        return [
            "Find all files named '*.xyz' in the system",  # Should find none
            "Search for the word 'xyzabc123notfound' in all files",  # Should find none
            "Show me lines 1000000 to 1000010 of README.md",  # Beyond file length
            "Use grep to find 'zzz[[[invalid regex' in files",  # Invalid regex (maybe)
            "Compare a file that doesn't exist with README.md",  # Missing file
            "Count words in a file called 'this_does_not_exist.txt'",  # Missing file
        ]

    def _preference_statement_queries(self):
        """Queries that state preferences (to test curator)."""
        return [
            "When showing me file contents, you can skip blank lines if there are many",
            "I prefer seeing grep results with line numbers",
            "When searching news, I'm interested in technology topics",
            "I like concise summaries rather than verbose explanations",
            "When you find errors in code, show me the surrounding context",
        ]

    def _capability_discovery_queries(self):
        """Queries that help discover what Jarvis can do."""
        return [
            "What tools do you have available for file operations?",
            "Can you search the web for information?",
            "What can you tell me about your memory system?",
            "How do you handle retries when tasks fail?",
            "What text processing tools can you use?",
        ]

    def get_random_query(self) -> str:
        """Get a random query from all categories."""
        all_queries = (
            self._file_exploration_queries() +
            self._code_analysis_queries() +
            self._text_processing_queries() +
            self._research_queries() +
            self._pattern_finding_queries() +
            self._comparative_queries() +
            self._intentionally_challenging_queries() +
            self._preference_statement_queries() +
            self._capability_discovery_queries()
        )

        return random.choice(all_queries)

    def run_query(self, query: str) -> dict:
        """Execute a single query and return results."""
        print(f"\n{'='*80}")
        print(f"Query #{self.session_count + 1}: {query}")
        print(f"{'='*80}")

        try:
            result = self.orchestrator.process_user_input(
                user_input=query,
                user_id=self.user_id
            )

            # Check if verified
            verified = result.get('verification', {}).get('verified', False)

            if verified:
                self.success_count += 1
                print(f"✅ VERIFIED")
            else:
                self.failure_count += 1
                print(f"❌ NOT VERIFIED")

            # Show response
            response = result.get('response', 'No response')
            print(f"\nResponse: {response[:200]}...")

            # Show retry info if any
            if 'retry_history' in result:
                retry_count = len(result['retry_history'].get('attempts', []))
                print(f"Retries: {retry_count}")

            return result

        except Exception as e:
            print(f"❌ ERROR: {e}")
            self.failure_count += 1
            return {'error': str(e)}

    def run_session(self, num_queries: int = 1, delay: int = 30):
        """Run a session with multiple queries."""
        print(f"\n🚀 Starting learning session with {num_queries} queries")
        print(f"⏱️  Delay between queries: {delay} seconds")
        print(f"🛑 Press Ctrl+C to stop gracefully\n")

        start_time = datetime.now()

        for i in range(num_queries):
            if self.interrupted:
                break

            query = self.get_random_query()
            self.run_query(query)
            self.session_count += 1

            # Show stats
            total = self.success_count + self.failure_count
            success_rate = (self.success_count / total * 100) if total > 0 else 0

            print(f"\n📊 Stats: {self.success_count}✅ / {self.failure_count}❌ ({success_rate:.1f}% success)")

            # Delay before next query (unless last one or interrupted)
            if i < num_queries - 1 and not self.interrupted:
                print(f"⏸️  Waiting {delay} seconds...\n")
                time.sleep(delay)

        elapsed = datetime.now() - start_time

        print(f"\n{'='*80}")
        print(f"🏁 Session Complete!")
        print(f"{'='*80}")
        print(f"Total queries: {self.session_count}")
        print(f"Successful: {self.success_count} ✅")
        print(f"Failed: {self.failure_count} ❌")
        print(f"Success rate: {success_rate:.1f}%")
        print(f"Time elapsed: {elapsed}")
        print(f"{'='*80}\n")

    def run_duration(self, hours: float, delay: int = 30):
        """Run for a specific duration."""
        print(f"\n🚀 Starting learning session for {hours} hours")
        print(f"⏱️  Delay between queries: {delay} seconds")
        print(f"🛑 Press Ctrl+C to stop gracefully\n")

        start_time = datetime.now()
        end_time = start_time + timedelta(hours=hours)

        while datetime.now() < end_time and not self.interrupted:
            query = self.get_random_query()
            self.run_query(query)
            self.session_count += 1

            # Show stats
            total = self.success_count + self.failure_count
            success_rate = (self.success_count / total * 100) if total > 0 else 0

            remaining = end_time - datetime.now()
            print(f"\n📊 Stats: {self.success_count}✅ / {self.failure_count}❌ ({success_rate:.1f}% success)")
            print(f"⏰ Time remaining: {remaining}")

            if datetime.now() < end_time and not self.interrupted:
                print(f"⏸️  Waiting {delay} seconds...\n")
                time.sleep(delay)

        elapsed = datetime.now() - start_time

        print(f"\n{'='*80}")
        print(f"🏁 Session Complete!")
        print(f"{'='*80}")
        print(f"Total queries: {self.session_count}")
        print(f"Successful: {self.success_count} ✅")
        print(f"Failed: {self.failure_count} ❌")
        print(f"Success rate: {success_rate:.1f}%")
        print(f"Time elapsed: {elapsed}")
        print(f"{'='*80}\n")


def parse_duration(duration_str: str) -> float:
    """Parse duration string like '8h', '30m', '2.5h' into hours."""
    duration_str = duration_str.lower().strip()

    if duration_str.endswith('h'):
        return float(duration_str[:-1])
    elif duration_str.endswith('m'):
        return float(duration_str[:-1]) / 60
    elif duration_str.endswith('s'):
        return float(duration_str[:-1]) / 3600
    else:
        # Assume hours if no suffix
        return float(duration_str)


def main():
    parser = argparse.ArgumentParser(
        description='Overnight learning script for Jarvis',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run 50 queries with 30 second delays
  python scripts/overnight_learning.py --sessions 50 --delay 30

  # Run for 8 hours with 45 second delays
  python scripts/overnight_learning.py --duration 8h --delay 45

  # Run for 30 minutes with 20 second delays
  python scripts/overnight_learning.py --duration 30m --delay 20

  # Quick test: 5 queries, 5 second delays
  python scripts/overnight_learning.py --sessions 5 --delay 5
        """
    )

    parser.add_argument(
        '--sessions',
        type=int,
        help='Number of queries to run'
    )

    parser.add_argument(
        '--duration',
        type=str,
        help='Duration to run (e.g., 8h, 30m, 2.5h)'
    )

    parser.add_argument(
        '--delay',
        type=int,
        default=30,
        help='Delay between queries in seconds (default: 30)'
    )

    parser.add_argument(
        '--config',
        type=str,
        default='config/config.yaml',
        help='Path to config file (default: config/config.yaml)'
    )

    args = parser.parse_args()

    # Validate arguments
    if not args.sessions and not args.duration:
        parser.error("Must specify either --sessions or --duration")

    if args.sessions and args.duration:
        parser.error("Cannot specify both --sessions and --duration")

    # Create runner
    print("🤖 Initializing Jarvis Learning Script...")
    runner = LearningScriptRunner(config_path=args.config)

    # Run session
    if args.sessions:
        runner.run_session(num_queries=args.sessions, delay=args.delay)
    else:
        hours = parse_duration(args.duration)
        runner.run_duration(hours=hours, delay=args.delay)


if __name__ == '__main__':
    main()
