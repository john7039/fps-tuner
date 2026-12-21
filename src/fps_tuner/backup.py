"""설정 백업과 기록 보관.

원칙: 백업 파일(current.json)은 "튜닝이 적용 중"일 때만 존재한다.
  - 있으면: 지금 튜닝이 적용된 상태
  - 없으면: 원래 상태
"""
import json
from datetime import datetime
from pathlib import Path

DEFAULT_DIR = Path.home() / ".fps_tuner" / "backup"


def _current_file(backup_dir: Path) -> Path:
    return backup_dir / "current.json"


def has_backup(backup_dir: Path = DEFAULT_DIR) -> bool:
    """적용 중인 백업이 있는지 확인한다."""
    return _current_file(backup_dir).exists()


def save_backup(settings: dict, backup_dir: Path = DEFAULT_DIR) -> bool:
    """바꾸기 전의 원래 설정을 저장한다.

    settings 예: {"전원 옵션": "균형 조정", "게임 모드": "꺼짐"}
    저장했으면 True, 이미 백업이 있어서 건너뛰었으면 False.
    """
    if has_backup(backup_dir):
        return False

    backup_dir.mkdir(parents=True, exist_ok=True)
    data = {
        "시간": datetime.now().isoformat(timespec="seconds"),
        "설정": settings,
    }
    _current_file(backup_dir).write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return True


def load_backup(backup_dir: Path = DEFAULT_DIR) -> dict | None:
    """적용 중인 백업을 읽는다. 없으면 None."""
    if not has_backup(backup_dir):
        return None
    return json.loads(_current_file(backup_dir).read_text(encoding="utf-8"))


def archive_backup(backup_dir: Path = DEFAULT_DIR) -> Path | None:
    """되돌리기가 끝난 백업을 history 폴더로 옮긴다.

    옮긴 파일 경로를 돌려준다. 옮길 백업이 없으면 None.
    """
    if not has_backup(backup_dir):
        return None

    history_dir = backup_dir / "history"
    history_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    target = history_dir / f"{stamp}.json"
    _current_file(backup_dir).rename(target)
    return target
