    const links = [...html.matchAll(/(?:href|src)=["']([^"'#]+)["']/gi)]
      .map(match => match[1])
      .filter(link => link.startsWith("./"));
    for (const link of links) {
      const target = path.resolve(path.dirname(file), link.split(/[?#]/)[0]);
      const rootPath = path.resolve(root);
      if (target !== rootPath && !target.startsWith(rootPath + path.sep)) {
        fail(page + " links outside the repository root: " + link);
        continue;
      }
      if (link.endsWith(".html") && !fs.existsSync(target)) {
        fail(page + " links to missing local page: " + link);
      }
    }