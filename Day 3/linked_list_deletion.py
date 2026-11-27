# Linked List - Deletion (Beginning, End, and By Value)

class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None

    def delete_at_beginning(self):
        if self.head is None:
            print("Linked list is empty")
            return

        self.head = self.head.next

    def delete_at_end(self):
        if self.head is None:
            print("Linked list is empty")
            return

        if self.head.next is None:
            self.head = None
            return

        current = self.head
        while current.next.next is not None:
            current = current.next
        current.next = None

    def delete_by_value(self, key):
        if self.head is None:
            print("Linked list is empty")
            return

        if self.head.data == key:
            self.head = self.head.next
            return

        current = self.head
        while current.next is not None and current.next.data != key:
            current = current.next

        if current.next is None:
            print("Value not found")
            return

        current.next = current.next.next

    def display(self):
        current = self.head
        while current is not None:
            print(current.data, end=" -> ")
            current = current.next
        print("None")


# Example
ll = LinkedList()
ll.head = Node(10)
ll.head.next = Node(20)
ll.head.next.next = Node(30)
ll.head.next.next.next = Node(40)

print("Original:")
ll.display()

ll.delete_at_beginning()
print("After deleting beginning:")
ll.display()

ll.delete_by_value(30)
print("After deleting 30:")
ll.display()

ll.delete_at_end()
print("After deleting end:")
ll.display()
