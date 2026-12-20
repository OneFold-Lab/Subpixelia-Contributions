# Subpixelia: networks and contributions

Trained networks of [Subpixelia](https://github.com/OneFold-Lab/Subpixelia), and what helpers send in. The code is in the main repository, which holds no networks.

**State:** private. No contributions are accepted yet.

| Folder | Content |
| ------ | ------- |
| [`trained/`](trained) | Networks that we trained and measured ourselves, one folder per feature, each with origin and measurements |
| `test/`, `judgement/`, `way/`, `network/` | Contributions, one file each. Created by the tool below when the first one arrives |

## Trained networks

| Feature | State |
| ------- | ----- |
| [Scale](trained/scale) | Ready to be tested on other GPUs |
| Edge, Clean, Shade | Trained, but short of their goals, so not here yet |

A network is added once it reaches its goal in recordings that were not used to train it. Its page names the training data with licences, the measurements, and what was not tested.

## Contributions

```sh
tools/collect_contributions.py . <files>   # takes files that were sent in
tools/check_store.py                       # checks everything that is kept here, as CI does for each pull request
```

The first one is a copy from the main repository, under Apache-2.0 as that. Change it there.

It checks each file, refuses what was changed, and keeps the rest. Only contributions under CC0 are accepted. Networks from helpers go to `network/` and count only after we have measured them.

No recordings, images or other large files belong here.

## Licence

Not decided yet for our own networks. It has to be settled before this repository becomes public.
