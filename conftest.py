def pytest_markdown_docs_globals():
    import gymnasium
    import shimmy

    import pettingzoo
    from pettingzoo.utils.all_modules import all_environments

    libs = {
        "pettingzoo": pettingzoo,
        "gymnasium": gymnasium,
        "shimmy": shimmy,
    }
    # Format: {"go_v6": <module ' pettingzoo.classic.go_v6'>, ...}
    envs = {name.split("/")[1]: module for name, module in all_environments.items()}
    libs.update(envs)
    return libs
