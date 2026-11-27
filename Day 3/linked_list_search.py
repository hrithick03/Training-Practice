# Linked List - Search

class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None

    def search(self, key):
        current = self.head
        position = 0

        while current is not None:
            if current.data == key:
                return position
            current = current.next
            position += 1

        return -1


# Example
ll = LinkedList()
ll.head = Node(10)
ll.head.next = Node(20)
ll.head.next.next = Node(30)

target = 20
pos = ll.search(target)
if pos != -1:
    print(f"{target} found at position {pos}")
else:
    print(f"{target} not found")
