from aiogram.fsm.state import State, StatesGroup


class AdminStates(StatesGroup):
    waiting_username_role = State()


class RoleStates(StatesGroup):
    waiting_role_name = State()
