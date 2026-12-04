@echo off
REM Run from the project directory after configuring profiles.yml and loading the PostgreSQL staging tables.

echo === Checking dbt connection ===
uv run dbt debug
if errorlevel 1 goto :failed

echo === Installing dbt packages ===
uv run dbt deps
if errorlevel 1 goto :failed

echo === Parsing project files ===
uv run dbt parse
if errorlevel 1 goto :failed

echo === Building models and running tests ===
uv run dbt build
if errorlevel 1 goto :failed

echo === Build command completed. Review the dbt test summary above. ===
goto :end

:failed
echo The command stopped with an error. Read the first dbt error above and check README.md.
exit /b 1

:end
pause