# Queue - Peek (View front element without removing)

queue = [10, 20, 30]
front = 0
rear = 2


def peek():
    if front == -1 or front > rear:
        print("Queue is Empty")
        return None
    return queue[front]


# Example
print("Front element:", peek())
