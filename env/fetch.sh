#!/bin/bash
# env/fetch.sh [file ...]   the runtimes, from their makers' addresses into env/dl/. A file that does not have the SHA-256 of env/SHA256SUMS is refused; one that has it is not fetched again.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"; mkdir -p dl
declare -A FROM=(
 [curl.tar.gz]=https://curl.se/download/curl-8.24.0.tar.gz
 [wget.tar.gz]=https://ftp.gnu.org/gnu/wget/wget-1.25.0.tar.gz
 [python.tar.xz]=https://www.python.org/ftp/python/3.15.3/Python-3.15.3.tar.xz
 [node.tar.xz]=https://nodejs.org/dist/v26.15.1/node-v26.15.1-linux-x64.tar.xz
 [go.tar.gz]=https://go.dev/dl/go1.27.5.linux-amd64.tar.gz
 [jdk.tar.gz]=https://github.com/adoptium/temurin27-binaries/releases/download/jdk-27.0.1.1%2B4/OpenJDK27U-jdk_x64_linux_hotspot_27.0.1.1_4.tar.gz
 [jdk25.tar.gz]=https://github.com/adoptium/temurin25-binaries/releases/download/jdk-25.0.5.1%2B2/OpenJDK25U-jdk_x64_linux_hotspot_25.0.5.1_2.tar.gz
 [jdk26.tar.gz]=https://github.com/adoptium/temurin26-binaries/releases/download/jdk-26.0.2.1%2B1/OpenJDK26U-jdk_x64_linux_hotspot_26.0.2.1_1.tar.gz
 [rustup-init]=https://static.rust-lang.org/rustup/archive/1.29.4/x86_64-unknown-linux-gnu/rustup-init
 [ruby.tar.gz]=https://cache.ruby-lang.org/pub/ruby/4.1/ruby-4.1.0.tar.gz
 [php.tar.xz]=https://www.php.net/distributions/php-8.6.1.tar.xz
 [composer.phar]=https://getcomposer.org/download/2.11.4/composer.phar
 [dotnet-install.sh]=https://raw.githubusercontent.com/dotnet/install-scripts/5147e32300a8e908f5d737c8cff63a76b4b63531/src/dotnet-install.sh
 [perl.tar.xz]=https://www.cpan.org/src/5.0/perl-5.44.0.tar.xz
 [cpanm]=https://raw.githubusercontent.com/miyagawa/cpanminus/1.7049/cpanm)
fits() { echo "$(awk -v f="$1" '$2 == f {print $1}' SHA256SUMS)  $2" | sha256sum -c --status 2>/dev/null; }
one() {
  [ -f "dl/$1" ] && fits "$1" "dl/$1" && return
  curl -sfL --retry 3 -o "dl/$1.part" "${FROM[$1]}" || { echo "FAILED to fetch $1 from ${FROM[$1]}"; return 1; }
  fits "$1" "dl/$1.part" || { echo "REFUSED $1: ${FROM[$1]} gave a file with another SHA-256 than env/SHA256SUMS"; return 1; }
  mv "dl/$1.part" "dl/$1"; echo "fetched $1"
}
[ $# -gt 0 ] || set -- "${!FROM[@]}"
p=(); for f in "$@"; do one "$f" & p+=($!); done
bad=0; for i in "${p[@]}"; do wait "$i" || bad=1; done; exit $bad
