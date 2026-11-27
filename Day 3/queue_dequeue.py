# Queue - Dequeue (Remove element from front)

queue = [10, 20, 30]
front = 0
rear = 2


def dequeue():
    global front, rear
    if front == -1 or front > rear:
        print("Queue Underflow")
        return None

    item = queue[front]
    front += 1
    if front > rear:
        front = rear = -1
    return item


# Example
print("Dequeued:", dequeue())
print("Dequeued:", dequeue())
print("Dequeued:", dequeue())
print("Dequeued:", dequeue())
