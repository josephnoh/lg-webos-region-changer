# Recovery / 복구

1. Do not reset or flash the TV after a failed operation. Keep the original local backup.
2. Reconnect with **Connect & inspect**. Read Configd, service country, SDX country/group and host.
3. Inspect the backup JSON phase: `config_pending`, `sdx_pending`, `verifying`, `verified`, `failed_review_required`, or `verification_failed`. Pending is not proof that a write did or did not happen.
4. If necessary, use **Restore backup** after reviewing the original country and confirming the same TV. The app checks its server fingerprint hash, exact model/webOS/firmware and country-table membership. Restore is experimental and may reboot the TV.
5. If identity/country reads or root authentication fail, stop. A backup is not a firmware image and cannot restore a TV that no longer provides the required APIs.
6. No automatic write recovery occurs on launch. This prevents replaying interrupted mutations. All records remain in the application-data folder. Do not publish backups or private keys.

한 단계만 적용된 경우에도 변경 명령을 반복하기 전에 조회부터 수행하세요. GUI 복구는 국가의 유효값을 다시 적용하는 방식이며 공장 DB를 바이트 단위로 복원하지 않습니다. 원래 override 존재 여부, 하드웨어 설정, 앱·약관·계정 상태는 복원 대상이 아닙니다.
