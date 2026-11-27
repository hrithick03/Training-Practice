# Stack - Pop (Remove element from top)

stack = [10, 20, 30]
top = 2


def pop():
    global top
    if top == -1:
        print("Stack Underflow")
        return None

    top -= 1
    return stack.pop()


# Example
print("Popped:", pop())
print("Popped:", pop())
print("Popped:", pop())
print("Popped:", pop())
