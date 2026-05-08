"""
Auth routes — register and login.
"""

from fastapi import APIRouter, Depends, HTTPException, status
import firebase_admin
from sqlalchemy.ext.asyncio import AsyncSession

from app import db
from app.api.deps import get_db
from app.core.security import verify_password, create_access_token, create_refresh_token
from app.crud import crud_user
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, GoogleLoginRequest
from app.services.auth_service import register_service, login_service, google_login_service
from app.core.config import Settings 
from sqlalchemy.orm import Session
from firebase_admin import auth, credentials

router = APIRouter()

if not firebase_admin._apps:
    try:
        cred = credentials.Certificate("firebase-admin.json") # Tên file thật của bạn
        firebase_admin.initialize_app(cred)
    except Exception as e:
        print(f"❌ Lỗi khởi tạo Firebase: {e}")


@router.post(
    "/register",
    # Loại bỏ response_model=TokenResponse nếu bạn muốn trả về cấu trúc tùy chỉnh bên dưới
    summary="Register a new user",
)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)):
    # 1. Kiểm tra email đã tồn tại chưa
    existing = await crud_user.get_by_email(db, email=body.email)
    if existing:
        # Thay vì raise trực tiếp, trả về dạng JSON mà Flutter đang chờ để dễ xử lý
        return {
            "status": "error",
            "message": "Email already registered"
        }

    # 2. Tạo user
    user = await crud_user.create_user(
        db,
        email=body.email,
        password=body.password,
        full_name=body.full_name,
    )

    # 3. Trả về cấu trúc mà Flutter mong đợi
    return {
        "status": "success",
        "access_token": create_access_token(subject=str(user.id)),
        "refresh_token": create_refresh_token(subject=str(user.id)),
        "user": {
            "uid": str(user.id), # Hoặc dùng UID từ firebase nếu bạn có lưu
            "email": user.email,
            "full_name": user.full_name,
            "created_at": user.created_at.isoformat() if user.created_at else None
        }
    }

@router.post("/login")
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)):
    user = await crud_user.get_by_email(db, email=body.email)
    if user is None or not verify_password(body.password, user.password_hash):
        return {"status": "error", "message": "Invalid email or password"}

    return {
        "status": "success",
        "access_token": create_access_token(subject=str(user.id)),
        "user": {
            "uid": str(user.id),
            "email": user.email,
            "full_name": user.full_name,
            "created_at": user.created_at.isoformat() if user.created_at else None
        }
    }

@router.post("/sync-firebase")
async def sync_firebase(data: dict, db: AsyncSession = Depends(get_db)):
    """
    Endpoint duy nhất xử lý cả Register và Login cho Firebase (Email/Pass & Google)
    """
    id_token = data.get("idToken")
    if not id_token:
        return {"status": "error", "message": "Missing idToken"}

    # 1. Xác thực Token với Firebase Admin SDK
    try:
        # Giải mã token để lấy thông tin từ Google/Firebase
        decoded_token = auth.verify_id_token(id_token)
        fb_uid = decoded_token['uid']
        email = decoded_token.get('email')
        name = decoded_token.get('name', 'User')
    except Exception as e:
        print(f"❌ Firebase Verify Error: {e}")
        raise HTTPException(status_code=401, detail="Token không hợp lệ hoặc đã hết hạn")

    # 2. Tìm User trong Database cục bộ theo firebase_uid
    # Đảm bảo hàm get_by_firebase_uid đã được định nghĩa trong crud_user
    user = await crud_user.get_by_firebase_uid(db, uid=fb_uid)

    if not user:
        # === LOGIC ĐĂNG KÝ (Lần đầu đăng nhập vào Server) ===
        print(f"🆕 Tạo user mới từ Firebase: {email}")
        user = await crud_user.create_user_from_firebase(
            db, 
            firebase_uid=fb_uid, 
            email=email,
            full_name=name,
            # Lấy thêm thông tin từ body nếu Flutter có gửi lên
            weight_kg=data.get('weight_kg'),
            height_cm=data.get('height_cm')
        )
    else:
        # === LOGIC ĐĂNG NHẬP (Đã có tài khoản trên Server) ===
        print(f"🔑 User tái đăng nhập: {email}")
        user = await crud_user.update_last_login(db, user_id=user.id)

    # 3. Tạo Token riêng của Server (JWT) để dùng cho các request sau này
    # Chúng ta dùng ID của User trong DB (MySQL/Postgres) làm subject
    access_token = create_access_token(subject=str(user.id))
    refresh_token = create_refresh_token(subject=str(user.id))

    return {
        "status": "success",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": {
            "uid": fb_uid,  # Trả về UID của Firebase để Flutter đồng bộ
            "email": user.email,
            "full_name": user.full_name,
            "created_at": user.created_at.isoformat() if hasattr(user, 'created_at') and user.created_at else None
        }
    }


@router.post("/google", response_model=TokenResponse)
def google_login(req: GoogleLoginRequest, db: Session = Depends(get_db)):
    try:
        token = google_login_service(db, req.id_token, Settings.GOOGLE_CLIENT_ID)
        return {"access_token": token}
    except Exception:
        raise HTTPException(status_code=401, detail="Google login failed")