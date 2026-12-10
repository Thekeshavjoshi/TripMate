
import json
import logging
from datetime import datetime, timezone

from agent.graph import run_tripmate


class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        for field in (
            "event",
            "tool_name",
            "arguments",
            "result_summary",
            "query",
        ):
            if hasattr(record, field):
                log_data[field] = getattr(record, field)

        if record.exc_info:
            log_data["exception"] = self.formatException(
                record.exc_info
            )

        return json.dumps(log_data, default=str)


def setup_logging():
    handler = logging.StreamHandler()
    handler.setFormatter(JSONFormatter())

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.handlers.clear()
    root_logger.addHandler(handler)


def main():
    setup_logging()

    print("\nWelcome to TripMate!")
    print("Your AI-powered travel assistant.")
    print("Type 'exit' to quit.\n")

    while True:
        try:
            query = input("You: ").strip()

            if query.lower() == "exit":
                print("TripMate: Happy travels! Goodbye.")
                break

            if not query:
                print("TripMate: Please enter a travel question.")
                continue

            response = run_tripmate(query)
            print(f"\nTripMate: {response}\n")

        except KeyboardInterrupt:
            print("\nTripMate: Goodbye!")
            break


if __name__ == "__main__":
    main()
