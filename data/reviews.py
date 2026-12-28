
from models.reviews import ReviewCreateRequest, ReviewUpdateRequest
from utils.data_generator import DataGenerator

class ReviewData:

    @staticmethod
    def creation_review_data(rating=5) -> ReviewCreateRequest:
        return ReviewCreateRequest(rating=rating, text=DataGenerator.generate_review_text())

    @staticmethod
    def update_review_data(rating=None) -> ReviewUpdateRequest:
        return ReviewUpdateRequest(rating=rating, text=DataGenerator.generate_review_text())

    @staticmethod
    def review_with_extra_field() -> dict:
        return {"rating": 5, "text": "Пробуем лишнее поле", "user_id": "no-such-field"}