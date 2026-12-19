.PHONY: up down reset shell status
up:      ; @test -f .env || cp .env.example .env; docker compose up -d --build
down:    ; docker compose down
reset:   ; docker compose down -v && docker compose up -d --build   # يعيد المختبر لحالته الأولى
shell:   ; docker exec -it -u student -w /home/student kali bash
status:  ; ./scripts/check-lab.sh
