from abc import ABC, abstractmethod
from datetime import date, timedelta


class LibraryItems(ABC):
    def __init__(self, title, item_id, copies_count):
        self.title = title
        self.item_id = item_id
        self.copies_count = copies_count
        self._record_date = {}          # member_id -> due_date

    @abstractmethod
    def barrowed_for(self):
        pass

    @abstractmethod
    def late_fee(self, days):
        pass

    def copy_available(self):
        if self.copies_count > 0:
            return True
        else:
            return False

    def borrow(self, member_id):
        if not self.copy_available():
            raise ValueError("No copies available")
        self.copies_count -= 1

        due_date = date.today() + timedelta(days=self.barrowed_for())
        self._record_date[member_id] = due_date

        return due_date

    def return_item(self, member_id):
        due_date = self._record_date.pop(member_id, None)
        self.copies_count += 1

        days_late = max(0, (date.today() - due_date).days) if due_date else 0

        return self.late_fee(days_late)

    def __str__(self):
        status = "Available" if self.copy_available() else "Checked out"
        return f"{self.title} [{status}]"


class Book(LibraryItems):
    def barrowed_for(self):
        return 21

    def late_fee(self, days_late):
        return days_late * 0.25


class Ebook(LibraryItems):
    def barrowed_for(self):
        return 14

    def late_fee(self, days_late):
        return 0


class Magazine(LibraryItems):
    def __init__(self, title, item_id):
        super().__init__(title, item_id, copies_count=1)

    def barrowed_for(self):
        return 7

    def late_fee(self, days_late):
        return days_late * 0.10


class Person:
    def __init__(self, name, person_id):
        self.name = name
        self.person_id = person_id


class Member(Person):
    def __init__(self, name, person_id):
        super().__init__(name, person_id)
        self.borrowed_items = []
        self.__fee_balance = 0.0

    def owes_balance(self):
        return self.__fee_balance > 0

    def add_fee(self, amount):
        self.__fee_balance += amount

    def pay_fee(self, amount):
        self.__fee_balance = max(0, self.__fee_balance - amount)

    def waive_fee(self):
        self.__fee_balance = 0


class Librarian(Person):
    def waive_member_fee(self, member):
        member.waive_fee()


class Library:
    def __init__(self):
        self.catalog = {}
        self.members = {}
        self.genres = set()

    def add_item(self, item, genre=None):
        self.catalog[item.item_id] = item
        if genre:
            self.genres.add(genre)

    def add_member(self, member):
        self.members[member.person_id] = member

    def search(self, keyword):
        keyword = keyword.lower()
        results = []
        for item in self.catalog.values():
            if keyword in item.title.lower():
                results.append(item)
        return results

    def __iter__(self):
        return iter(self.catalog.values())

    def __len__(self):
        return len(self.catalog)


def main():
    library = Library()

    # --- sample data ---
    library.add_item(Book("Dune", "b001", 2), genre="Sci-Fi")
    library.add_item(Ebook("Atomic Habits", "e001", 5), genre="Self-Help")
    library.add_item(Magazine("Time", "m001"), genre="News")

    member1 = Member("Ayesha", "mem001")
    member2 = Member("Bilal", "mem002")
    library.add_member(member1)
    library.add_member(member2)

    while True:
        print("\n1) Search  2) Borrow  3) Return  4) List all  5) Quit")
        choice = input("Choose an option: ").strip()

        match choice:
            case "1":
                keyword = input("Search title: ")
                results = library.search(keyword)
                if results:
                    for item in results:
                        print(item)
                else:
                    print("No matches found")

            case "2":
                item_id = input("Item ID: ").strip()
                member_id = input("Member ID: ").strip()

                item = library.catalog.get(item_id)
                if item:
                    try:
                        due_date = item.borrow(member_id)
                        print(f"Borrowed. Due back: {due_date}")
                    except ValueError as e:
                        print(e)
                else:
                    print("Item not found")

            case "3":
                item_id = input("Item ID: ").strip()
                member_id = input("Member ID: ").strip()

                item = library.catalog.get(item_id)
                if item:
                    fee = item.return_item(member_id)
                    if fee > 0:
                        member = library.members.get(member_id)
                        if member:
                            member.add_fee(fee)
                        print(f"Returned. Late fee charged: ${fee:.2f}")
                    else:
                        print("Returned. No late fee.")
                else:
                    print("Item not found")

            case "4":
                for item in library:
                    print(item)

            case "5":
                print("Goodbye!")
                break

            case _:
                print("Invalid choice, try again")


if __name__ == "__main__":
    main()