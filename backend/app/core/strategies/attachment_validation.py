from abc import ABC, abstractmethod
import io
from pathlib import Path
from threading import Lock
import zipfile

MAX_ATTACHMENT_BYTES = 20 * 1024 * 1024  # 20 MB theo Ràng buộc chk_attachment_shape


class AttachmentValidatorStrategy(ABC):
    """Giao diện Strategy kiểm tra nội dung thực của tệp đính kèm theo định dạng."""

    @property
    @abstractmethod
    def extension(self) -> str:
        """Phần mở rộng chữ thường, ví dụ '.pdf'."""

    @property
    @abstractmethod
    def expected_mime(self) -> str:
        """MIME type chuẩn tương ứng với định dạng tệp."""

    @abstractmethod
    def validate_content(self, data: bytes) -> None:
        """Kiểm tra cấu trúc nhị phân / nội dung thực của tệp; ném ValueError nếu không hợp lệ."""


class PdfValidationStrategy(AttachmentValidatorStrategy):
    """Chiến lược kiểm tra tệp PDF dựa trên chữ ký magic bytes `%PDF-`."""

    @property
    def extension(self) -> str:
        return ".pdf"

    @property
    def expected_mime(self) -> str:
        return "application/pdf"

    def validate_content(self, data: bytes) -> None:
        if b"%PDF-" not in data[:1024]:
            raise ValueError("Nội dung tệp không đúng định dạng PDF hợp lệ")


class DocxValidationStrategy(AttachmentValidatorStrategy):
    """Chiến lược kiểm tra tệp Word (.docx) dựa trên cấu trúc gói OOXML ZIP."""

    @property
    def extension(self) -> str:
        return ".docx"

    @property
    def expected_mime(self) -> str:
        return "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

    def validate_content(self, data: bytes) -> None:
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as zf:
                names = set(zf.namelist())
        except (zipfile.BadZipFile, OSError) as exc:
            raise ValueError("Nội dung tệp không đúng định dạng DOCX hợp lệ") from exc
        if "[Content_Types].xml" not in names or not any(n.startswith("word/") for n in names):
            raise ValueError("Nội dung tệp không phải tài liệu Word (.docx) hợp lệ")


class AttachmentValidationContext:
    """
    Context (kết hợp Singleton) chọn đúng `AttachmentValidatorStrategy` theo phần mở rộng tệp.
    Tuân thủ Open/Closed Principle: có thể đăng ký thêm định dạng mới qua `register()`.
    """

    _instance: "AttachmentValidationContext | None" = None
    _lock: Lock = Lock()

    def __init__(self, strategies: list[AttachmentValidatorStrategy] | None = None) -> None:
        self._strategies: dict[str, AttachmentValidatorStrategy] = {}
        for strategy in strategies or [PdfValidationStrategy(), DocxValidationStrategy()]:
            self.register(strategy)

    @classmethod
    def get_instance(cls) -> "AttachmentValidationContext":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    def register(self, strategy: AttachmentValidatorStrategy) -> None:
        self._strategies[strategy.extension.lower()] = strategy

    def get_strategy(self, extension: str) -> AttachmentValidatorStrategy | None:
        return self._strategies.get(extension.lower())

    @property
    def allowed_mimes(self) -> dict[str, str]:
        return {ext: s.expected_mime for ext, s in self._strategies.items()}

    def validate(self, file_name: str | None, declared_mime: str | None, data: bytes) -> tuple[str, str]:
        """Kiểm tra tên tệp, dung lượng (≤ 20 MB), MIME type và ủy quyền kiểm tra nội dung cho Strategy."""
        raw_name = (file_name or "").strip()
        if not raw_name or "/" in raw_name or "\\" in raw_name or len(raw_name) > 255:
            raise ValueError("Tên tệp đính kèm không hợp lệ")
        safe_name = Path(raw_name).name
        if not safe_name or safe_name in {".", ".."}:
            raise ValueError("Tên tệp đính kèm không hợp lệ")

        ext = Path(safe_name).suffix.lower()
        strategy = self.get_strategy(ext)
        if strategy is None:
            raise ValueError("Chỉ chấp nhận tệp định dạng PDF (.pdf) hoặc DOCX (.docx)")

        if declared_mime:
            cleaned_mime = declared_mime.split(";", 1)[0].strip().lower()
            if cleaned_mime and cleaned_mime not in {strategy.expected_mime, "application/octet-stream"}:
                raise ValueError(f"MIME type của tệp {ext} phải là {strategy.expected_mime}")

        if not data:
            raise ValueError("Tệp đính kèm không được rỗng")
        if len(data) > MAX_ATTACHMENT_BYTES:
            raise ValueError("Dung lượng tệp vượt quá giới hạn tối đa 20 MB")

        strategy.validate_content(data)
        return safe_name, strategy.expected_mime


attachment_validator = AttachmentValidationContext.get_instance()
