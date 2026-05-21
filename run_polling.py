import logging

from app.bot.polling_worker import LukTeamPollingWorker


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)


if __name__ == "__main__":
    worker = LukTeamPollingWorker()
    worker.start()