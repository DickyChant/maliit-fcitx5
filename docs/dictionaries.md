# Pinyin dictionaries

Maliit keeps its own Pinyin vocabulary. If you only use Pinyin in Maliit, there’s nothing to configure. If you also use Fcitx5 in other apps, you can share words between the two local profiles in your account.

Sharing is optional. It works on one machine and stays off until you run a command.

## Before you start

On Debian, install the dictionary tools.

```sh
sudo apt install libime-bin
```

Run the commands below as your regular user from the source directory. For a package installation, replace `./share-pinyin` with `maliit-fcitx5-share-pinyin`. Each Fcitx5 instance loads changes the next time it starts.

## Add a word list

Save a UTF-8 file such as `~/words.txt` outside the repository. Put one word on each line, followed by its Pinyin with apostrophes between syllables and a final zero.

```text
猫云键盘 mao'yun'jian'pan 0
```

Compile the list as an extra dictionary for both profiles. Repeat after editing the file.

```sh
./share-pinyin install ~/words.txt
```

## Copy learned words

```sh
./share-pinyin sync
```

This takes a snapshot of each saved Pinyin `user.dict` and makes it available as an extra dictionary in the other profile. Repeat the command to refresh the snapshots. An engine may still have new words in memory. If a source dictionary is missing, its previous snapshot is cleared.

!!! warning "Private vocabulary"
    Snapshots can contain personal words. They stay in the `shared-pinyin` directory under [Maliit’s private profile](development.md#storage). Keep them out of bug reports.

## Stop sharing { #remove }

```sh
./share-pinyin remove
```

This removes the shared copies and links. Words learned independently remain in each profile. The tool leaves the original dictionaries, typing histories and Mozc data alone.
