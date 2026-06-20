import time


def run_worker() -> None:
    # 异步任务 Worker 占位。
    # 后续可接入 Kafka/Redpanda/Redis Stream，从队列中消费 Agent 任务。
    print("AI async task worker started (skeleton)")
    while True:
        time.sleep(10)
