from modules import *

def menu():
    print("\n=== Online Library Management System ===")
    print("1. Register new member")
    print("2. Add new book")
    print("3. List all books")
    print("4. Search books")
    print("5. Show member details")
    print("6. Update book stock")
    print("7. Update member email")
    print("8. Delete member")
    print("9. Delete book")
    print("10. Borrow book")
    print("11. Return book")
    print("12. Top 5 most borrowed books")
    print("13. Overdue members")
    print("14. Borrow count per member")
    print("0. Exit")

def main():
    while True:
        menu()
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            name = input("Enter member name: ")
            email = input("Enter member email: ")
            res = add_member(name, email)
            print("Member added:", res)

        elif choice == "2":
            title = input("Enter book title: ")
            author = input("Enter author: ")
            category = input("Enter category: ")
            stock = int(input("Enter stock: "))
            res = add_book(title, author, category, stock)
            print("Book added:", res)

        elif choice == "3":
            books = list_books()
            if books:
                print("Books Available:")
                for b in books:
                    print(f"- {b['title']} by {b['author']} | Category: {b['category']} | Stock: {b['stock']}")
            else:
                print("No books found.")

        elif choice == "4":
            keyword = input("Enter keyword to search (title/author/category): ")
            results = search_books(keyword)
            if results:
                print("Search Results:")
                for r in results:
                    print(f"- {r['title']} by {r['author']} | Category: {r['category']} | Stock: {r['stock']}")
            else:
                print("No books matched your search.")

        elif choice == "5":
            member_id = int(input("Enter member ID: "))
            details = member_details(member_id)
            if details["member"]:
                member = details["member"][0]
                print(f"{member['name']} ({member['email']})")
                borrowed = details["borrowed_books"]
                if borrowed:
                    print("Borrowed Books:")
                    for b in borrowed:
                        print(f"- {b['books']['title']} by {b['books']['author']} | Borrowed on: {b['borrow_date']}")
                else:
                    print("No borrowed books.")
            else:
                print("Member not found.")

        elif choice == "6":
            book_id = int(input("Enter book ID to update stock: "))
            stock = int(input("Enter new stock: "))
            res = update_book_stock(book_id, stock)
            print("Stock updated:", res)

        elif choice == "7":
            member_id = int(input("Enter member ID to update email: "))
            email = input("Enter new email: ")
            res = update_member_email(member_id, email)
            print("Member email updated:", res)

        elif choice == "8":
            member_id = int(input("Enter member ID to delete: "))
            res = delete_member(member_id)
            print(res if "error" in res else "Member deleted successfully.")

        elif choice == "9":
            book_id = int(input("Enter book ID to delete: "))
            res = delete_book(book_id)
            print(res if "error" in res else "Book deleted successfully.")

        elif choice == "10":
            member_id = int(input("Enter member ID: "))
            book_id = int(input("Enter book ID: "))
            res = borrow_book(member_id, book_id)
            print(res if "error" in res else f"Borrow successful! Record ID: {res[0]['record_id']}")

        elif choice == "11":
            record_id = int(input("Enter borrow record ID to return: "))
            res = return_book(record_id)
            print("Book returned successfully." if res.get("success") else f"Error: {res}")

        elif choice == "12":
            print(top_borrowed_books())

        elif choice == "13":
            print(overdue_members())

        elif choice == "14":
            print(total_borrowed_per_member())

        elif choice == "0":
            print(" Exiting system. Goodbye!")
            break

        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
