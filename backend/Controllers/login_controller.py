from backend.models.user_model import UserModel

class LoginController:

    def __init__(self):
        self.user_model = UserModel()

    def login(self, username, password):
        user = self.user_model.verify_user(username, password)

        if user:
            return True, user
        else:
            return False, None
