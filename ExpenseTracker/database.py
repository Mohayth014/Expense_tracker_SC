import pymongo
import streamlit as st

class Database:
    def __init__(self, uri="mongodb://localhost:27017/", db_name="expense_tracker"):
        try:
            self.client = pymongo.MongoClient(uri)
            self.db = self.client[db_name]
            self.users = self.db['users']
            # Optional: Ensure username and email are unique indexes
            self.users.create_index("username", unique=True)
            self.users.create_index("email", unique=True)
        except Exception as e:
            st.error(f"Error connecting to MongoDB: {e}")

    def insert_user(self, user_data):
        try:
            self.users.insert_one(user_data)
            return True
        except pymongo.errors.DuplicateKeyError:
            return False

    def get_user_by_username(self, username):
        return self.users.find_one({"username": username})

    def get_user_by_email(self, email):
        return self.users.find_one({"email": email})

    def update_user(self, username, update_data):
        result = self.users.update_one({"username": username}, {"$set": update_data})
        return result.modified_count > 0

    # Expense Operations
    def insert_expense(self, expense_data):
        try:
            result = self.db['expenses'].insert_one(expense_data)
            return True
        except Exception as e:
            st.error(f"Error inserting expense: {e}")
            return False

    def get_user_expenses(self, username):
        return list(self.db['expenses'].find({"username": username}))

    def update_expense(self, expense_id, update_data):
        from bson.objectid import ObjectId
        try:
            result = self.db['expenses'].update_one({"_id": ObjectId(expense_id)}, {"$set": update_data})
            return result.modified_count > 0
        except Exception as e:
            st.error(f"Error updating expense: {e}")
            return False

    def delete_expense(self, expense_id):
        from bson.objectid import ObjectId
        try:
            result = self.db['expenses'].delete_one({"_id": ObjectId(expense_id)})
            return result.deleted_count > 0
        except Exception as e:
            st.error(f"Error deleting expense: {e}")
            return False

    # Category Operations
    def get_custom_categories(self, username):
        return list(self.db['categories'].find({"username": username}))

    def add_custom_category(self, category_data):
        try:
            # Check if category already exists for this user
            existing = self.db['categories'].find_one({
                "username": category_data['username'],
                "name": {"$regex": f"^{category_data['name']}$", "$options": "i"}
            })
            if existing:
                return False
            self.db['categories'].insert_one(category_data)
            return True
        except Exception as e:
            st.error(f"Error adding category: {e}")
            return False

    # Budgeting Operations
    def set_monthly_budget(self, username, month_str, limit):
        try:
            self.db['budgets'].update_one(
                {"username": username, "month": month_str},
                {"$set": {"limit": float(limit)}},
                upsert=True
            )
            return True
        except Exception as e:
            st.error(f"Error setting budget: {e}")
            return False

    def get_monthly_budget(self, username, month_str):
        budget = self.db['budgets'].find_one({"username": username, "month": month_str})
        return budget['limit'] if budget else None

    def get_monthly_expenses_total(self, username, month_str):
        # month_str is expected to be in "YYYY-MM" format
        try:
            from datetime import datetime
            start_date = datetime.strptime(f"{month_str}-01", "%Y-%m-%d")
            
            # Simple hack to get the next month
            if start_date.month == 12:
                end_date = start_date.replace(year=start_date.year+1, month=1)
            else:
                end_date = start_date.replace(month=start_date.month+1)
                
            expenses = self.db['expenses'].find({
                "username": username,
                "date": {"$gte": start_date, "$lt": end_date}
            })
            return sum(exp.get('amount', 0) for exp in expenses)
        except Exception as e:
            st.error(f"Error calculating expenses: {e}")
            return 0.0

db = Database()
