# Queue - Display / Traversal

queue = [10, 20, 30]
front = 0
rear = 2


def display():
    if front == -1 or front > rear:
        print("Queue is Empty")
        return

    print("Queue elements:", end=" ")
    for i in range(front, rear + 1):
        print(queue[i], end=" ")
    print()


# Example
display()
