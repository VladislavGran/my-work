from flask import request, Blueprint
from flask_restx import Api, Resource, fields
from app.models import User, Tweet, Media, Like, Follow
from werkzeug.utils import secure_filename
import os

# Настройки для загрузки медиа
UPLOAD_FOLDER = './uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# === Blueprint + Api ===
main_bp = Blueprint('main', __name__)
api = Api(main_bp, doc='/docs')

# Регистрируем маршруты
def register_routes(app, db):
    # === Твиты ===
    @api.route('/tweets')
    class TweetList(Resource):
        @api.response(201, 'Твит создан')
        @api.response(404, 'Пользователь не найден')
        def post(self):
            api_key = request.headers.get('api-key')
            data = request.json
            tweet_data = data.get('tweet_data')
            media_ids = data.get('tweet_media_ids', [])

            user = User.query.filter_by(id=api_key).first()
            if not user:
                return {'result': False, 'error_type': 'UserNotFound', 'error_message': 'User not found'}, 404

            tweet = Tweet(content=tweet_data, author_id=user.id, media_ids=media_ids)
            db.session.add(tweet)
            db.session.commit()

            return {'result': True, 'tweet_id': tweet.id}, 201

    @api.route('/tweets/<int:id>')
    class TweetDetail(Resource):
        @api.response(200, 'Твит удалён')
        @api.response(404, 'Твит не найден')
        @api.response(403, 'Недостаточно прав')
        def delete(self, id):
            api_key = request.headers.get('api-key')
            tweet = Tweet.query.get(id)

            if not tweet:
                return {'result': False, 'error_type': 'TweetNotFound', 'error_message': 'Tweet not found'}, 404

            if tweet.author_id != int(api_key):
                return {'result': False, 'error_type': 'Unauthorized', 'error_message': 'You can only delete your own tweets'}, 403

            db.session.delete(tweet)
            db.session.commit()

            return {'result': True}, 200

    # === Медиа ===
    @api.route('/medias')
    class MediaUpload(Resource):
        @api.response(201, 'Файл загружен')
        @api.response(400, 'Некорректный файл')
        @api.response(404, 'Пользователь не найден')
        def post(self):
            api_key = request.headers.get('api-key')
            file = request.files.get('form')

            if not file or not allowed_file(file.filename):
                return {'result': False, 'error_type': 'FileNotFound', 'error_message': 'No valid file provided'}, 400

            user = User.query.filter_by(id=api_key).first()
            if not user:
                return {'result': False, 'error_type': 'UserNotFound', 'error_message': 'User not found'}, 404

            filename = secure_filename(file.filename)
            file_path = os.path.join(UPLOAD_FOLDER, filename)
            file.save(file_path)

            media = Media(url=file_path)
            db.session.add(media)
            db.session.commit()

            return {'result': True, 'media_id': media.id}, 201

    # === Лайки ===
    @api.route('/tweets/<int:id>/likes')
    class LikeTweet(Resource):
        @api.response(201, 'Лайк поставлен')
        @api.response(404, 'Твит или пользователь не найден')
        def post(self, id):
            api_key = request.headers.get('api-key')
            tweet = Tweet.query.get(id)
            user = User.query.filter_by(id=api_key).first()

            if not tweet or not user:
                return {'result': False, 'error_type': 'NotFound', 'error_message': 'Tweet or user not found'}, 404

            like = Like(tweet_id=tweet.id, user_id=user.id)
            db.session.add(like)
            db.session.commit()

            return {'result': True}, 201

        @api.response(200, 'Лайк удалён')
        @api.response(404, 'Лайк не найден')
        def delete(self, id):
            api_key = request.headers.get('api-key')
            tweet = Tweet.query.get(id)
            user = User.query.filter_by(id=api_key).first()

            if not tweet or not user:
                return {'result': False, 'error_type': 'NotFound', 'error_message': 'Tweet or user not found'}, 404

            like = Like.query.filter_by(tweet_id=tweet.id, user_id=user.id).first()
            if not like:
                return {'result': False, 'error_type': 'LikeNotFound', 'error_message': 'Like not found'}, 404

            db.session.delete(like)
            db.session.commit()

            return {'result': True}, 200

    # === Подписки ===
    @api.route('/users/<int:id>/follow')
    class FollowUser(Resource):
        @api.response(201, 'Подписка выполнена')
        @api.response(404, 'Пользователь не найден')
        def post(self, id):
            api_key = request.headers.get('api-key')
            user = User.query.filter_by(id=api_key).first()

            if not user:
                return {'result': False, 'error_type': 'UserNotFound', 'error_message': 'User not found'}, 404

            follow = Follow(follower_id=user.id, following_id=id)
            db.session.add(follow)
            db.session.commit()

            return {'result': True}, 201

        @api.response(200, 'Подписка удалена')
        @api.response(404, 'Подписка не найдена')
        def delete(self, id):
            api_key = request.headers.get('api-key')
            user = User.query.filter_by(id=api_key).first()

            if not user:
                return {'result': False, 'error_type': 'UserNotFound', 'error_message': 'User not found'}, 404

            follow = Follow.query.filter_by(follower_id=user.id, following_id=id).first()
            if not follow:
                return {'result': False, 'error_type': 'FollowNotFound', 'error_message': 'Follow not found'}, 404

            db.session.delete(follow)
            db.session.commit()

            return {'result': True}, 200
