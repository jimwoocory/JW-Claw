
"""
CLI 入口
"""

import asyncio
import click
import os
from pathlib import Path

from .core import (
    QueryEngine,
    QueryEngineConfig,
    feature,
    FEATURE_FLAGS,
)
from .tools import (
    FileReadTool,
    FileWriteTool,
    FileEditTool,
    BashTool,
    GlobTool,
    GrepTool,
)


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """Claude Code Flat - Claude Code 的开源平替"""
    pass


@cli.command()
@click.option("--model", default="claude-3-sonnet-20240229", help="使用的模型")
@click.option("--api-key", envvar="ANTHROPIC_API_KEY", help="API Key")
@click.option("--api-base", help="API 基础 URL")
@click.option("--cwd", default=".", help="工作目录")
def repl(model: str, api_key: str, api_base: str, cwd: str):
    """启动交互式 REPL"""
    click.echo("🦞 Claude Code Flat REPL")
    click.echo("输入 'exit' 或 'quit' 退出\n")

    config = QueryEngineConfig(
        model=model,
        api_key=api_key,
        api_base=api_base,
    )

    engine = QueryEngine(config)
    engine.register_tools([
        FileReadTool(),
        FileWriteTool(),
        FileEditTool(),
        BashTool(),
        GlobTool(),
        GrepTool(),
    ])
    engine.set_context(cwd=os.path.abspath(cwd))

    engine.permission_manager.add_rule("FileRead(*)", allow=True)
    engine.permission_manager.add_rule("Glob(*)", allow=True)
    engine.permission_manager.add_rule("Grep(*)", allow=True)

    async def run_repl():
        while True:
            try:
                user_input = click.prompt("&gt;&gt;&gt;", prompt_suffix=" ")
                if user_input.lower() in ["exit", "quit"]:
                    click.echo("再见！")
                    break

                response = await engine.query(user_input)
                click.echo(f"\n{response}\n")
            except KeyboardInterrupt:
                click.echo("\n输入 'exit' 退出")
            except Exception as e:
                click.echo(f"\n错误: {e}\n")

    asyncio.run(run_repl())


@cli.command()
def status():
    """显示状态信息"""
    click.echo("🦞 Claude Code Flat")
    click.echo(f"版本: 0.1.0")
    click.echo()
    click.echo("功能标志:")
    for flag, enabled in FEATURE_FLAGS.items():
        status = "✅" if enabled else "❌"
        click.echo(f"  {status} {flag}")


@cli.command()
@click.argument("message")
@click.option("--model", default="claude-3-sonnet-20240229")
@click.option("--cwd", default=".")
def ask(message: str, model: str, cwd: str):
    """单次查询"""
    config = QueryEngineConfig(model=model)
    engine = QueryEngine(config)
    engine.register_tools([
        FileReadTool(),
        GlobTool(),
        GrepTool(),
    ])
    engine.set_context(cwd=os.path.abspath(cwd))

    async def run():
        response = await engine.query(message)
        click.echo(response)

    asyncio.run(run())


def main():
    cli()


if __name__ == "__main__":
    main()

