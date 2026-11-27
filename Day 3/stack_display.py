# Stack - Display / Traversal (Top to Bottom)

stack = [10, 20, 30]
top = 2


def display():
    if top == -1:
        print("Stack is Empty")
        return

    print("Stack elements (top to bottom):", end=" ")
    for i in range(top, -1, -1):
        print(stack[i], end=" ")
    print()


# Example
display()
