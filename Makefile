.PHONY: lcm-up lcm-down lcm-ps lcm-logs

lcm-up:   ; docker compose up -d --wait
lcm-down: ; docker compose down
lcm-ps:   ; docker compose ps
lcm-logs: ; docker compose logs --tail 100 -f