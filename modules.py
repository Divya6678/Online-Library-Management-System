from db import supabase
from datetime import datetime, timezone, timedelta

# ---------------- CREATE ----------------
def add_member(name, email):
    return supabase.table("members").insert({"name": name, "email": email}).execute().data

def add_book(title, author, category, stock=1):
    return supabase.table("books").insert({
        "title": title, "author": author, "category": category, "stock": stock
    }).execute().data

# ---------------- READ ----------------
def list_books():
    return supabase.table("books").select("*").execute().data

def search_books(keyword):
    return supabase.table("books").select("*") \
        .or_(f"title.ilike.%{keyword}%,author.ilike.%{keyword}%,category.ilike.%{keyword}%") \
        .execute().data

def member_details(member_id):
    member = supabase.table("members").select("*").eq("member_id", member_id).execute().data
    borrowed = supabase.table("borrow_records").select("*, books(title,author)") \
        .eq("member_id", member_id).is_("return_date", None).execute().data
    return {"member": member, "borrowed_books": borrowed}

# ---------------- UPDATE ----------------
def update_book_stock(book_id, new_stock):
    return supabase.table("books").update({"stock": new_stock}).eq("book_id", book_id).execute().data

def update_member_email(member_id, new_email):
    return supabase.table("members").update({"email": new_email}).eq("member_id", member_id).execute().data

# ---------------- DELETE ----------------
def delete_member(member_id):
    borrowed = supabase.table("borrow_records").select("*") \
        .eq("member_id", member_id).is_("return_date", None).execute().data
    if borrowed:
        return {"error": "Member has borrowed books, cannot delete"}
    return supabase.table("members").delete().eq("member_id", member_id).execute().data

def delete_book(book_id):
    borrowed = supabase.table("borrow_records").select("*") \
        .eq("book_id", book_id).is_("return_date", None).execute().data
    if borrowed:
        return {"error": "Book is currently borrowed, cannot delete"}
    return supabase.table("books").delete().eq("book_id", book_id).execute().data

# ---------------- TRANSACTIONS ----------------
def borrow_book(member_id, book_id):
    book = supabase.table("books").select("*").eq("book_id", book_id).execute().data[0]
    if book["stock"] <= 0:
        return {"error": "Book not available"}

    supabase.table("books").update({"stock": book["stock"] - 1}).eq("book_id", book_id).execute()
    res = supabase.table("borrow_records").insert({
        "member_id": member_id, "book_id": book_id
    }).execute()
    return res.data

def return_book(record_id):
    supabase.table("borrow_records").update({
        "return_date": datetime.utcnow().isoformat()
    }).eq("record_id", record_id).execute()

    record = supabase.table("borrow_records").select("*").eq("record_id", record_id).execute().data[0]
    book = supabase.table("books").select("*").eq("book_id", record["book_id"]).execute().data[0]

    supabase.table("books").update({"stock": book["stock"] + 1}).eq("book_id", book["book_id"]).execute()
    return {"success": True}

# ---------------- REPORTS ----------------

def top_borrowed_books():
    try:
        resp = supabase.table("borrow_records").select("book_id").execute()
        if not resp.data:
            return "No borrow records found."

        borrow_count = {}
        for r in resp.data:
            book_id = r["book_id"]
            book_resp = supabase.table("books").select("title,author").eq("book_id", book_id).execute()
            if book_resp.data:
                book = book_resp.data[0]
                key = (book["title"], book["author"])
                borrow_count[key] = borrow_count.get(key, 0) + 1

        if borrow_count:
            top5 = sorted(borrow_count.items(), key=lambda x: x[1], reverse=True)[:5]
            result = "Top 5 Most Borrowed Books:\n"
            for (title, author), count in top5:
                result += f"- {title} by {author} → Borrowed {count} times\n"
            return result
        else:
            return "No books have been borrowed yet."

    except Exception as e:
        return f"Error in top_borrowed_books: {e}"


def overdue_members():
    try:
        resp = supabase.table("borrow_records").select("member_id, borrow_date").is_("return_date", None).execute()
        if not resp.data:
            return "No borrowed books found."

        overdue_list = []
        for r in resp.data:
            borrow_date = datetime.fromisoformat(r["borrow_date"].replace("Z", "+00:00"))
            if datetime.now(timezone.utc) - borrow_date > timedelta(days=14):
                member_id = r["member_id"]
                mem_resp = sb.table("members").select("name,email").eq("member_id", member_id).execute()
                if mem_resp.data:
                    member = mem_resp.data[0]
                    overdue_list.append((member["name"], member["email"], borrow_date.date()))

        if overdue_list:
            result = "Members with Overdue Books (>14 days):\n"
            for name, email, date in overdue_list:
                result += f"- {name} ({email}) borrowed on {date}\n"
            return result
        else:
            return "No members have overdue books."

    except Exception as e:
        return f"Error in overdue_members: {e}"


def total_borrowed_per_member():
    try:
        resp = supabase.table("borrow_records").select("member_id").execute()
        if not resp.data:
            return "No borrow records found."

        count_dict = {}
        for r in resp.data:
            member_id = r["member_id"]
            mem_resp = supabase.table("members").select("name").eq("member_id", member_id).execute()
            if mem_resp.data:
                member = mem_resp.data[0]
                key = (member_id, member["name"])
                count_dict[key] = count_dict.get(key, 0) + 1

        if count_dict:
            result = "Total Books Borrowed per Member:\n"
            for (mid, name), count in count_dict.items():
                result += f"- {name} (ID: {mid}) → {count} books borrowed\n"
            return result
        else:
            return "No books have been borrowed by any member."

    except Exception as e:
        return f"Error in total_borrowed_per_member: {e}"