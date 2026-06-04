def get_user_name(user_dict):
    return user_dict['user_id']


def divide(a, b):
    return a / b


if __name__ == "__main__":
    user = {"id": 123, "name": "Fatima", "email": "f@example.com"}
    print(get_user_name(user))