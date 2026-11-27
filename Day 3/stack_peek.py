# Stack - Peek (View top element without removing)

stack = [10, 20, 30]
top = 2


def peek():
    if top == -1:
        print("Stack is Empty")
        return None
    return stack[top]


# Example
print("Top element:", peek())
