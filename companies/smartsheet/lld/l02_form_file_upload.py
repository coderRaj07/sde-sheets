"""
L2. Design a file-upload component for an existing form-submission system  —  OOP
Source: Smartsheet Senior Software Engineer, Glassdoor, November 2026 (LLD of HLD H6).

Question
    An existing system accepts form submissions. Add file-upload fields without
    breaking it: validate files, store them, scan them, attach them to submissions,
    clean up uploads that are never used.

Design (SOLID, each piece swappable)
    * StorageBackend (interface) — presign_put / move / delete. S3Storage, LocalStorage.
    * FileValidator (interface) — chain of validators: SizeValidator, TypeValidator
      (extension + declared MIME), later MagicBytesValidator after upload.
    * Scanner (interface) — ClamAV, or a fake in tests.
    * Upload — state machine: PENDING -> UPLOADED -> READY | REJECTED; EXPIRED.
    * UploadService — create_upload (validate metadata, return presigned URL),
      on_uploaded (scan, move to clean storage), attach (check owner + READY),
      expire_orphans.
    * FormSubmissionService — the existing service, extended: a FileField in the form
      schema; submit() asks UploadService to attach each upload id.
    Open/closed: new validators, scanners or storage need no change to the services.
"""
from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum


class UploadState(Enum):
    PENDING = "pending"
    UPLOADED = "uploaded"
    READY = "ready"
    REJECTED = "rejected"
    EXPIRED = "expired"


@dataclass
class Upload:
    id: str
    owner: str
    form_id: str
    filename: str
    size: int
    content_type: str
    key: str
    state: UploadState = UploadState.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    submission_id: str | None = None


class StorageBackend(ABC):
    @abstractmethod
    def presign_put(self, key: str, content_type: str, expires_s: int) -> str: ...
    @abstractmethod
    def move(self, src: str, dst: str) -> None: ...
    @abstractmethod
    def delete(self, key: str) -> None: ...


class InMemoryStorage(StorageBackend):
    def __init__(self) -> None:
        self.objects: dict[str, bytes] = {}

    def presign_put(self, key, content_type, expires_s):
        return f"https://storage.example/{key}?sig=fake&exp={expires_s}"

    def move(self, src, dst):
        self.objects[dst] = self.objects.pop(src)

    def delete(self, key):
        self.objects.pop(key, None)


class ValidationError(ValueError):
    pass


class FileValidator(ABC):
    @abstractmethod
    def validate(self, filename: str, size: int, content_type: str) -> None: ...


class SizeValidator(FileValidator):
    def __init__(self, max_bytes: int):
        self.max_bytes = max_bytes

    def validate(self, filename, size, content_type):
        if not 0 < size <= self.max_bytes:
            raise ValidationError(f"{filename}: size {size} not in (0, {self.max_bytes}]")


class TypeValidator(FileValidator):
    def __init__(self, allowed: dict[str, str]):  # extension -> mime
        self.allowed = allowed

    def validate(self, filename, size, content_type):
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        if self.allowed.get(ext) != content_type:
            raise ValidationError(f"{filename}: type {content_type} not allowed")


class Scanner(ABC):
    @abstractmethod
    def is_clean(self, data: bytes) -> bool: ...


class FakeScanner(Scanner):
    def is_clean(self, data):
        return b"EICAR" not in data


class UploadService:
    def __init__(self, storage: StorageBackend, validators: list[FileValidator], scanner: Scanner,
                 ttl: timedelta = timedelta(hours=24)):
        self.storage, self.validators, self.scanner, self.ttl = storage, validators, scanner, ttl
        self.uploads: dict[str, Upload] = {}

    def create_upload(self, owner, form_id, filename, size, content_type) -> tuple[Upload, str]:
        for v in self.validators:
            v.validate(filename, size, content_type)
        uid = str(uuid.uuid4())
        up = Upload(uid, owner, form_id, filename, size, content_type, key=f"quarantine/{uid}")
        self.uploads[uid] = up
        return up, self.storage.presign_put(up.key, content_type, expires_s=900)

    def on_uploaded(self, upload_id: str) -> Upload:
        """Called by the storage event (S3 ObjectCreated) — runs in a worker."""
        up = self.uploads[upload_id]
        up.state = UploadState.UPLOADED
        data = self.storage.objects.get(up.key, b"") if isinstance(self.storage, InMemoryStorage) else b""
        if not self.scanner.is_clean(data):
            up.state = UploadState.REJECTED
            self.storage.delete(up.key)
            return up
        clean_key = f"clean/{up.form_id}/{up.id}"
        self.storage.move(up.key, clean_key)
        up.key, up.state = clean_key, UploadState.READY
        return up

    def attach(self, upload_id: str, owner: str, form_id: str, submission_id: str) -> None:
        up = self.uploads.get(upload_id)
        if not up or up.owner != owner or up.form_id != form_id:
            raise PermissionError("upload does not belong to this user/form")
        if up.state is not UploadState.READY:
            raise ValidationError(f"upload {upload_id} is {up.state.value}")
        if up.submission_id and up.submission_id != submission_id:
            raise ValidationError("upload already attached")
        up.submission_id = submission_id

    def expire_orphans(self, now: datetime) -> int:
        n = 0
        for up in self.uploads.values():
            if (up.submission_id is None and up.state in (UploadState.PENDING, UploadState.UPLOADED, UploadState.READY)
                    and now - up.created_at > self.ttl):
                self.storage.delete(up.key)
                up.state = UploadState.EXPIRED
                n += 1
        return n


@dataclass
class FormField:
    name: str
    kind: str  # "text" | "number" | "file"
    required: bool = False


class FormSubmissionService:
    def __init__(self, uploads: UploadService):
        self.uploads = uploads
        self.forms: dict[str, list[FormField]] = {}
        self.submissions: dict[str, dict] = {}
        self.idempotency: dict[str, str] = {}

    def submit(self, form_id: str, user: str, data: dict, idempotency_key: str) -> str:
        if idempotency_key in self.idempotency:
            return self.idempotency[idempotency_key]
        fields = self.forms[form_id]
        for f in fields:
            if f.required and f.name not in data:
                raise ValidationError(f"{f.name} is required")
        sid = str(uuid.uuid4())
        for f in fields:
            if f.kind == "file" and f.name in data:
                self.uploads.attach(data[f.name], user, form_id, sid)
        self.submissions[sid] = {"form_id": form_id, "user": user, "data": data}
        self.idempotency[idempotency_key] = sid
        return sid


if __name__ == "__main__":
    storage = InMemoryStorage()
    svc = UploadService(storage, [SizeValidator(5_000_000), TypeValidator({"pdf": "application/pdf"})], FakeScanner())
    forms = FormSubmissionService(svc)
    forms.forms["f1"] = [FormField("name", "text", True), FormField("resume", "file", True)]

    up, url = svc.create_upload("u1", "f1", "cv.pdf", 1200, "application/pdf")
    assert url.startswith("https://") and up.state is UploadState.PENDING
    storage.objects[up.key] = b"%PDF-1.7 ..."           # browser PUTs to the presigned URL
    assert svc.on_uploaded(up.id).state is UploadState.READY
    sid = forms.submit("f1", "u1", {"name": "Raj", "resume": up.id}, idempotency_key="k1")
    assert forms.submit("f1", "u1", {"name": "Raj", "resume": up.id}, idempotency_key="k1") == sid

    bad, _ = svc.create_upload("u1", "f1", "x.pdf", 10, "application/pdf")
    storage.objects[bad.key] = b"EICAR"
    assert svc.on_uploaded(bad.id).state is UploadState.REJECTED
    for args in (("u1", "f1", "x.exe", 10, "application/x-msdownload"), ("u1", "f1", "big.pdf", 10**9, "application/pdf")):
        try:
            svc.create_upload(*args)
            raise AssertionError("validation missed")
        except ValidationError:
            pass
    orphan, _ = svc.create_upload("u2", "f1", "o.pdf", 10, "application/pdf")
    assert svc.expire_orphans(datetime.now() + timedelta(days=2)) == 1
    print("l02 ok")
