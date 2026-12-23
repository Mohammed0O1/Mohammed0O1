LEVEL ?= 1
DC = docker compose -f levels/level$(LEVEL)/docker-compose.yml --env-file .env
.PHONY: up down reset logs status shell verify tunnel
up:     ; @test -f .env || cp .env.example .env; $(DC) up -d --build
down:   ; $(DC) down
reset:  ; $(DC) down -v && $(DC) up -d --build      # يعيد المستوى لحالته الأولى
logs:   ; $(DC) logs -f --tail=50
status: ; LEVEL=$(LEVEL) ./scripts/check-lab.sh
shell:  ; docker exec -it -u student -w /home/student l$(LEVEL)-kali bash
verify: ; @LEVEL=$(LEVEL) SKIP_UP=$(SKIP_UP) ./scripts/verify.sh   # تحقّق تلقائي + تقرير
tunnel: ; ./scripts/tunnel.sh                                      # نفق عام للتدريب عن بُعد
