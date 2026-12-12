#!/bin/sh
# 公開した回の再生ページを取って、手で入れた字幕（日本語・英語）が出ているかを並べる。
# 回と動画の ID は EPISODES.md から取る。下書き・限定公開のうちは見えない。
# 日本語の手入れの字幕がない回は NG。英語は第10弾から（それより前はなくてよい）。
# 「英語 (アメリカ合衆国)」（.en-US）は、公開後にオートダビングの行へ英語字幕を入れた回（第10・11弾）。
set -eu
cd "$(dirname "$0")/.."

ng=0
ep=""
while IFS= read -r line; do
	case "$line" in
	"- "*) ep=$(printf '%s' "$line" | sed 's/^- //; s/：.*//') ;;
	*"動画: https://youtu.be/"*)
		id=${line##*youtu.be/}
		tracks=$(curl -s "https://www.youtube.com/watch?v=$id" |
			grep -o '"captionTracks":\[[^]]*\]' | grep -o '"vssId":"[^"]*"' |
			sed 's/"vssId":"//; s/"$//' | tr '\n' ' ')
		ja=$(printf ' %s' "$tracks" | grep -q ' \.ja ' && echo ok || echo なし)
		en=$(printf ' %s' "$tracks" | grep -Eq ' \.en(-[A-Z]+)? ' && echo ok || echo なし)
		n=$(printf '%s' "$ep" | sed -n 's/^第\([0-9]*\)弾.*/\1/p')
		mark=OK
		[ "$ja" = なし ] && mark=NG
		[ "$en" = なし ] && [ -n "$n" ] && [ "$n" -ge 10 ] && mark=NG
		[ "$mark" = NG ] && ng=$((ng + 1))
		printf '%s  %s  日本語 %s / 英語 %s  (%s)\n' "$mark" "$ep" "$ja" "$en" "$tracks"
		;;
	esac
done < EPISODES.md

[ "$ng" -eq 0 ] || { echo "$ng 件、字幕が足りない回があります（Studio の /video/<ID>/translations）"; exit 1; }
