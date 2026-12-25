# Contributing

Thanks for helping keep this dataset accurate. It lists startup grants, AI and cloud credits, fellowships and perks that take **0% equity**.

## Ways to contribute

- **Add a program** that is missing.
- **Update a program** whose amount, deadline, eligibility or link has changed.
- **Report a problem** by opening an issue if a program closed, started taking equity, or has a broken link.

You can also submit a program on [ZeroEquity](https://zeroequity.fund/submit).

## Before you open a pull request

1. Check that the program takes no equity. Programs that require equity, SAFE notes, revenue share or token allocations in exchange for funding are out of scope.
2. Link the official program or application page run by the provider. Third-party blog posts and aggregators are not accepted as the source.
3. Only include amounts, deadlines and eligibility rules that the official page states. If no amount is published, say so instead of estimating.
4. Search `data/programs.json` to make sure the program is not already listed under another name.

## What to include for a new program

| Field | Description |
| --- | --- |
| `name` | Official program name |
| `provider` | Organization running the program |
| `category` | One of `ai-credits`, `cloud-credits`, `govt-grant`, `private-grant`, `fellowship`, `saas-perks` |
| `maxValue` | Maximum value as stated by the provider |
| `equity` | Must be `0% (Non-dilutive)` |
| `deadlineType` | `Rolling`, `Cohort` or `Fixed` |
| `deadlineDate` | ISO date for fixed deadlines, otherwise empty |
| `regions` | Where applicants can be based, for example `Global` |
| `stages` | Eligible stages, for example `Idea / Pre-incorporation`, `MVP / Pre-revenue`, `Early Revenue`, `Solo Founder Friendly` |
| `url` | Official application page |

## Pull request checklist

- [ ] The program takes 0% equity.
- [ ] The official URL is included and loads.
- [ ] Amounts and deadlines match the official page.
- [ ] The change is described briefly in the pull request, with the source link.

## How the files are generated

`README.md`, `data/programs.json` and `data/programs.csv` are generated from the ZeroEquity catalog by `scripts/build_dataset.py`. Maintainers merge accepted changes into the catalog and regenerate these files, so small edits to the data files may be folded in during review.

## License

By contributing, you agree that your contributions are licensed under the [MIT License](LICENSE).
