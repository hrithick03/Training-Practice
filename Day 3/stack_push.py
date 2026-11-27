# Stack - Push (Insert element onto top)

stack = []
top = -1


def push(item):
    global top
    stack.append(item)
    top += 1
    print(f"Pushed: {item}")


# Example
push(10)
push(20)
push(30)
print("Stack:", stack)
