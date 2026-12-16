# app/auth/base.py
# Defines the sign-in and sign-out shape that the auth method must follow.
# Called by: app/auth/local_auth.py, app/auth/service.py


class AuthProvider:
    def get_current_user_id(self):
        raise NotImplementedError

    def sign_in(self, user_id):
        raise NotImplementedError

    def sign_out(self):
        raise NotImplementedError
