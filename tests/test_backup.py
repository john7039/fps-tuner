"""backup.py 테스트 — 매번 pytest가 만든 빈 임시 폴더(tmp_path)에서 돌린다."""
from fps_tuner import backup


def test_처음_백업은_저장된다(tmp_path):
    assert backup.save_backup({"전원 옵션": "균형 조정"}, tmp_path) is True
    assert backup.has_backup(tmp_path)


def test_규칙1_백업이_있으면_덮어쓰지_않는다(tmp_path):
    backup.save_backup({"전원 옵션": "균형 조정"}, tmp_path)  # 월요일
    assert backup.save_backup({"전원 옵션": "고성능"}, tmp_path) is False  # 화요일

    data = backup.load_backup(tmp_path)
    assert data["설정"]["전원 옵션"] == "균형 조정"  # 진짜 원래 값이 남아 있다


def test_백업에는_시간과_설정이_있다(tmp_path):
    backup.save_backup({"전원 옵션": "균형 조정"}, tmp_path)
    data = backup.load_backup(tmp_path)
    assert "시간" in data
    assert data["설정"] == {"전원 옵션": "균형 조정"}


def test_규칙2_되돌린_뒤_기록_폴더로_옮겨진다(tmp_path):
    backup.save_backup({"전원 옵션": "균형 조정"}, tmp_path)
    moved = backup.archive_backup(tmp_path)

    assert not backup.has_backup(tmp_path)  # 적용 중인 백업은 없어지고
    assert moved.parent.name == "history"  # history 폴더에 남는다
    assert moved.exists()


def test_되돌린_뒤에는_새_값이_다시_백업된다(tmp_path):
    backup.save_backup({"전원 옵션": "균형 조정"}, tmp_path)  # 이번 주 월요일
    backup.archive_backup(tmp_path)  # 이번 주 수요일 revert
    assert backup.save_backup({"전원 옵션": "절전"}, tmp_path) is True  # 다음 주 월요일

    data = backup.load_backup(tmp_path)
    assert data["설정"]["전원 옵션"] == "절전"  # 오래된 백업이 아니라 새 값


def test_백업이_없으면_읽기와_옮기기는_None(tmp_path):
    assert backup.load_backup(tmp_path) is None
    assert backup.archive_backup(tmp_path) is None
