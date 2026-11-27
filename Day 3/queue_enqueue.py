# Queue - Enqueue (Insert element at rear)

queue = []
front = -1
rear = -1


def enqueue(item):
    global front, rear
    if front == -1:
        front = 0
    queue.append(item)
    rear += 1
    print(f"Enqueued: {item}")


# Example
enqueue(10)
enqueue(20)
enqueue(30)
print("Queue:", queue)
