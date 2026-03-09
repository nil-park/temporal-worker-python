FG_BOLD := \033[1m
FG_BLACK := \033[30m
FG_WHITE := \033[97m
BG_GREEN := \033[42m
BG_YELLOW := \033[43m
BG_BLUE := \033[44m
BG_PINK := \033[45m
RESET := \033[0m

define SET_VERSION_SCRIPT
import sys
import tomlkit

version = sys.argv[1]
with open('pyproject.toml', 'r') as f:
    data = tomlkit.load(f)
data['project']['version'] = version
with open('pyproject.toml', 'w') as f:
    f.write(tomlkit.dumps(data))
endef
export SET_VERSION_SCRIPT

build: # TODO: use dynamic versioning
	@echo -e "\n$(BG_BLUE)$(FG_WHITE)$(FG_BOLD) uv build $(RESET)\n"
	@trap 'uv run --quiet python -c "$$SET_VERSION_SCRIPT" 0.0.0' EXIT; \
	uv run --quiet python -c "$$SET_VERSION_SCRIPT" 1.0.0; \
	uv build

format:
	@echo -e "\n$(BG_BLUE)$(FG_WHITE)$(FG_BOLD) ruff check --fix $(RESET)"
	@uv run ruff check --fix
	@echo -e "\n$(BG_GREEN)$(FG_WHITE)$(FG_BOLD) ruff format $(RESET)"
	@uv run ruff format
	@echo -e "\n$(BG_YELLOW)$(FG_BLACK)$(FG_BOLD) pyright $(RESET)\n"
	@uv run pyright
	@echo -e "\n$(BG_PINK)$(FG_WHITE)$(FG_BOLD) pytest $(RESET)\n"
	@uv run pytest

test:
	@echo -e "\n$(BG_BLUE)$(FG_WHITE)$(FG_BOLD) ruff check $(RESET)"
	@uv run ruff check
	@echo -e "\n$(BG_YELLOW)$(FG_BLACK)$(FG_BOLD) pyright $(RESET)\n"
	@uv run pyright
	@echo -e "\n$(BG_PINK)$(FG_WHITE)$(FG_BOLD) pytest $(RESET)\n"
	@uv run pytest
