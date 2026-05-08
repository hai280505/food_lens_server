from sqlalchemy.orm import Session
from app.crud.food_crud import create_food
from app.schemas.food_schema import FoodCreate


def create_food_service(db: Session, food: FoodCreate):
    return create_food(db, food)

def get_food_by_id_service(db: Session, food_id: int):
    return get_food_by_id(db, food_id)