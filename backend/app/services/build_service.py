"""Build orchestration service for SwiftPM projects."""
import json
import subprocess
import asyncio
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.build import Build, BuildStatus, BuildTarget
from app.models.project import Project, ProjectStatus


class BuildService:
    """Service for managing SwiftPM builds and artifacts."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def trigger_build(
        self,
        project_id: int,
        target: BuildTarget = BuildTarget.SIMULATOR,
        configuration: str = "debug",
    ) -> Build:
        """Trigger a SwiftPM build for a project.

        Args:
            project_id: ID of the project to build
            target: Build target (device, simulator, macos)
            configuration: Build configuration (debug, release)

        Returns:
            Created Build record
        """
        from app.core.config import get_settings

        settings = get_settings()

        # Get project
        stmt = select(Project).where(Project.id == project_id)
        result = await self.session.execute(stmt)
        project = result.scalar_one_or_none()

        if not project:
            raise ValueError(f"Project {project_id} not found")

        # Update project status to BUILDING
        project.status = ProjectStatus.BUILDING
        await self.session.flush()

        # Create build record
        build = Build(
            project_id=project_id,
            target=target,
            configuration=configuration,
            status=BuildStatus.RUNNING,
            started_at=datetime.now(timezone.utc),
        )
        self.session.add(build)

        # Trigger swift build
        await self._run_swift_build(project, build, target, configuration, settings)
        await self.session.flush()

        # Update build status based on result
        await self._update_build_result(build, settings)

        # Update project status based on build result
        if build.status == BuildStatus.SUCCESS:
            project.status = ProjectStatus.BUILD_SUCCESS
        else:
            project.status = ProjectStatus.BUILD_FAILED

        await self.session.flush()

        return build

    async def _run_swift_build(
        self,
        project: Project,
        build: Build,
        target: BuildTarget,
        configuration: str,
        settings,
    ) -> None:
        """Run swift build command."""
        project_path = Path(project.path)

        # Validate project directory exists and contains Package.swift
        if not project_path.is_dir():
            raise ValueError(
                f"Project path does not exist: {project_path}"
            )
        package_swift = project_path / "Package.swift"
        if not package_swift.is_file():
            raise ValueError(
                f"Package.swift not found in project directory: {project_path}"
            )

        cmd = ["swift", "build"]

        # Add target if not simulator
        if target == BuildTarget.DEVICE:
            cmd.extend(["--target", "arm64-apple-ios"])
        elif target == BuildTarget.MACOS:
            cmd.extend(["--target", "x86_64-apple-macos"])
        # SIMULATOR default, no extra target flag needed

        # Add configuration
        if configuration == "release":
            cmd.append("--release")

        try:
            process = await asyncio.wait_for(
                asyncio.create_subprocess_exec(
                    *cmd,
                    cwd=str(project_path),
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                ),
                timeout=300,
            )
            output = ""
            stdout, stderr = await process.communicate()
            if process.returncode != 0:
                build.error_message = f"Swift build failed with exit code {process.returncode}"
                build.status = BuildStatus.FAILED
            output = stdout.decode("utf-8", errors="replace") + stderr.decode("utf-8", errors="replace")
        except asyncio.TimeoutError:
            build.error_message = "Build timed out after 300 seconds"
            build.status = BuildStatus.FAILED
            build.completed_at = datetime.now(timezone.utc)
            await self._process_build_output(build, build.error_message, settings)
            return
        except Exception as e:
            build.error_message = f"Failed to run swift build: {str(e)}"
            build.status = BuildStatus.FAILED
            build.completed_at = datetime.now(timezone.utc)
            await self._process_build_output(build, build.error_message, settings)
            return

        # Process output and update build record
        await self._process_build_output(build, output, settings)

    async def _process_build_output(
        self, build: Build, output: str, settings
    ) -> None:
        """Process swift build output and extract artifacts."""
        # Ensure output is a string; default to empty if None
        if output is None:
            output = ""
        lines = output.split("\n")

        # Parse swift build output for artifacts and logs
        artifacts = []
        for line in lines:
            stripped = line.strip()
            # Look for produced artifact paths in swift build output
            if stripped.endswith(".app") or stripped.endswith(".swiftmodule") or "Build succeeded" in stripped:
                artifacts.append(stripped)

        if artifacts:
            build.artifact_path = json.dumps(artifacts)
            build.status = BuildStatus.SUCCESS
            build.log_path = output
        else:
            # Check for success indicators even without .app paths
            if "Build succeeded" in output:
                build.status = BuildStatus.SUCCESS
                build.log_path = output
                build.artifact_path = json.dumps([])
            elif "already up to date" in output.lower():
                build.status = BuildStatus.SUCCESS
                build.log_path = output
                build.artifact_path = json.dumps([])
            else:
                build.error_message = "Build failed or produced no artifacts"
                build.status = BuildStatus.FAILED
                build.log_path = output

        build.completed_at = datetime.now(timezone.utc)

    async def _update_build_result(self, build: Build, settings) -> None:
        """Update build result after swift build completes."""
        if build.status == BuildStatus.SUCCESS:
            build.status = BuildStatus.SUCCESS
            build.completed_at = datetime.now(timezone.utc)
        else:
            build.status = BuildStatus.FAILED
            if not build.error_message:
                build.error_message = "Swift build failed"
            build.completed_at = datetime.now(timezone.utc)

    async def get_build(self, build_id: int) -> Optional[Build]:
        """Get a build by ID."""
        stmt = select(Build).where(Build.id == build_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_builds(self, project_id: int) -> list[Build]:
        """List builds for a project."""
        stmt = select(Build).where(Build.project_id == project_id).order_by(Build.created_at.desc())
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
