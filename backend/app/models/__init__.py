from app.models.user import User

from app.models.destination import Destination
from app.models.destination_image import DestinationImage
from app.models.search_history import SearchHistory
from app.models.category import Category
from app.models.activity import Activity
from app.models.booking import Booking
from app.models.destination_mapping import (
    DestinationCategory,
    DestinationActivity,
)
from app.models.homestay import Homestay
from app.models.homestay_image import HomestayImage
from app.models.inquiry import Inquiry
from app.models.saved_trip import SavedTrip, TripItem
from app.models.recommendation_log import RecommendationLog
from app.models.review import Review
from app.models.favorite import Favorite
from app.models.destination_embedding import DestinationEmbedding
from app.models.sentiment_analysis import SentimentAnalysis
