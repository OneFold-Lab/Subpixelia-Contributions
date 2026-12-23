# Subpixelia: networks and contributions

Trained networks of [Subpixelia](https://github.com/OneFold-Lab/Subpixelia), and what helpers send in. The code is in the main repository, which holds no networks.

**State:** no contributions are accepted yet. The program for helpers is not published.

| Folder | Content |
| ------ | ------- |
| [`trained/`](trained) | Networks that we trained and measured ourselves, one folder per feature, each with origin and measurements |
| `test/`, `judgement/`, `way/` | Contributions, one file each. Created by the tool below when the first one arrives |

## Trained networks

| Feature | State |
| ------- | ----- |
| [Scale](trained/scale) | Ready to be tested on other GPUs; elliptical, needs Subpixelia with pull request #116 or later |
| [Scale, round](trained/scale-round) | Replaced by the one above; stays for older versions of Subpixelia |
| Edge, Clean, Shade | Trained, but short of their goals, so not here yet |

A network is added once it reaches its goal in recordings that were not used to train it. Its page names the training data with licences, the measurements, and what was not tested.

## Contributions

```sh
tools/collect_contributions.py . <files>   # takes files that were sent in
tools/collect_contributions.py . --cards <file>   # writes the list of graphics cards from the test reports
tools/check_store.py                       # checks everything that is kept here, as CI does for each pull request
```

The first one is a copy from the main repository, under Apache-2.0 as that. Change it there.

It checks each file, refuses what was changed, and keeps the rest. Only contributions under CC0 are accepted. Networks from helpers are not accepted: training was taken out of the program.

No recordings, images or other large files belong here.

## Licence

- **Our trained networks** (`trained/`): Apache-2.0, see [LICENSE](LICENSE). Each page names the training data and the credit that comes with them.
- **Contributions** (`test/`, `judgement/`, `way/`): CC0-1.0. Helpers agree to that before they send anything.
- **Tools** (`tools/`): Apache-2.0, as in the main repository.
