#!/bin/bash
# env/install.sh [shell python node go java rust ruby php dotnet perl]   everything the clients of these languages need, from nothing; without a name, all of it.
# It starts itself again in the sandbox of ./box, which has the network here and can write to env/ and clients/ only. The runtimes come from their makers (env/fetch.sh), the libraries
# from the registries in the versions of env/locks/. What is done is marked in env/done/ and not done again.
set -euo pipefail
ALL="shell python node go java rust ruby php dotnet perl"
if [ ! -d /lab ]; then
  cd "$(dirname "${BASH_SOURCE[0]}")/.."; mkdir -p env/{home,root/bin,src,dl,log,done,js/run,rb,php-lib,go-src,rust-src,java-lib}
  exec systemd-run --user --scope -q -p MemoryMax="${MEMORY:-4G}" -p MemorySwapMax=0 nice -n 10 ./box install bash /lab/env/install.sh ${@:-$ALL}
fi
cd /lab/env; R=/lab/env/root; J=${JOBS:-3}
fetch() { bash fetch.sh "$@"; }
unpack() { mkdir -p "$2"; tar -xf "dl/$1" -C "$2" --strip-components=1; }
once() { exec 9> "done/$1.lock"; flock 9; [ -f "done/$1" ] || { ( set -euo pipefail; "part_$1" ) > "log/$1.log" 2>&1 || { echo "FAILED $1, the end of env/log/$1.log:"; tail -5 "log/$1.log"; exit 1; }; touch "done/$1"; echo "ok $1"; }; exec 9>&-; }
part_curl()   { fetch curl.tar.gz; unpack curl.tar.gz src/curl; cd src/curl; ./configure --prefix="$R" --with-openssl --without-libpsl --disable-ldap --without-libssh2 --disable-static; make -j$J; make install; }
part_wget()   { fetch wget.tar.gz; unpack wget.tar.gz src/wget; cd src/wget; ./configure --prefix="$R" --with-ssl=gnutls --without-libpsl --disable-ntlm --disable-nls --disable-pcre --disable-pcre2; make -j$J; make install; }
part_python() { fetch python.tar.xz; unpack python.tar.xz src/python; cd src/python; ./configure --prefix="$R/python" --with-ensurepip=install; make -j$J; make install; }
part_pylibs() { "$R/python/bin/python3" -m venv py; py/bin/pip install -r locks/py.lock; }
part_node()   { fetch node.tar.xz; unpack node.tar.xz "$R/node"; }
part_js()     { cp locks/package.json locks/package-lock.json js/; cd js; npm ci --no-audit --no-fund; }
part_go()     { fetch go.tar.gz; unpack go.tar.gz "$R/go"; }
part_golibs() { cp locks/go.mod locks/go.sum go-src/; cd go-src; GOPATH=$R/gopath GOTOOLCHAIN=local go mod download; }
part_jdk()    { fetch jdk.tar.gz jdk25.tar.gz jdk26.tar.gz; unpack jdk.tar.gz "$R/jdk"; unpack jdk25.tar.gz "$R/jdk25"; unpack jdk26.tar.gz "$R/jdk26"; }
part_jars()   { cd java-lib; M=https://repo1.maven.org/maven2; for u in org/apache/httpcomponents/client5/httpclient5/5.7/httpclient5-5.7.jar org/apache/httpcomponents/core5/httpcore5/5.5.1/httpcore5-5.5.1.jar \
                  org/apache/httpcomponents/core5/httpcore5-h2/5.5.1/httpcore5-h2-5.5.1.jar org/slf4j/slf4j-api/1.7.36/slf4j-api-1.7.36.jar com/squareup/okhttp3/okhttp-jvm/5.5.1/okhttp-jvm-5.5.1.jar \
                  com/squareup/okio/okio-jvm/3.18.1/okio-jvm-3.18.1.jar org/jetbrains/kotlin/kotlin-stdlib/2.1.21/kotlin-stdlib-2.1.21.jar; do curl -sfLO "$M/$u"; done; sha256sum -c ../locks/jars.lock; }
part_rust()   { fetch rustup-init; chmod +x dl/rustup-init; CARGO_HOME=$R/cargo RUSTUP_HOME=$R/rustup dl/rustup-init -y --profile minimal --default-toolchain 1.101.0 --no-modify-path; cp locks/Cargo.toml locks/Cargo.lock rust-src/; }
part_ruby()   { fetch ruby.tar.gz; unpack ruby.tar.gz src/ruby; cd src/ruby; ./configure --prefix="$R/ruby" --disable-install-doc --enable-shared; make -j$J; make install; }
part_gems()   { cp locks/Gemfile locks/Gemfile.lock rb/; cd rb; bundle config set --local path vendor; bundle config set --local frozen true; bundle install; }
part_php()    { fetch php.tar.xz composer.phar; unpack php.tar.xz src/php; cd src/php; PKG_CONFIG_PATH=$R/lib/pkgconfig LDFLAGS="-Wl,-rpath,$R/lib" ./configure --prefix="$R/php" --disable-all --enable-cli --disable-cgi --disable-phpdbg \
                  --with-curl --with-openssl --enable-filter --enable-mbstring --disable-mbregex --enable-tokenizer --enable-phar --with-zlib --enable-ctype --enable-pcntl; make -j$J; make install; cp /lab/env/dl/composer.phar "$R/bin/composer.phar"; }
part_phplibs() { cp locks/composer.json locks/composer.lock php-lib/; cd php-lib; php "$R/bin/composer.phar" install --no-interaction; }
part_dotnet() { fetch dotnet-install.sh; bash dl/dotnet-install.sh --version 11.0.101 --install-dir "$R/dotnet" --no-path; }
part_perl()   { fetch perl.tar.xz cpanm; unpack perl.tar.xz src/perl; cd src/perl; ./Configure -des -Dprefix="$R/perl" -Dman1dir=none -Dman3dir=none; make -j$J; make install; cp /lab/env/dl/cpanm "$R/perl/bin/cpanm"; chmod +x "$R/perl/bin/cpanm"; }
part_cpan()   { cpanm -n https://cpan.metacpan.org/authors/id/O/OA/OALDERS/libwww-perl-6.83.tar.gz; perl -MLWP -e 'print LWP->VERSION'; }
if [ "$1" = one ]; then shift; for p in "$@"; do once "$p"; done; exit; fi
declare -A PARTS=([shell]="curl wget" [python]="python pylibs" [node]="node js" [go]="go golibs" [java]="jdk jars" [rust]="rust" [ruby]="ruby gems" [php]="curl php phplibs" [dotnet]="dotnet" [perl]="perl cpan")
declare -A BUILD=([go]=.go [java]=.java [rust]=.rs [dotnet]=.cs)
for l in "$@"; do [ -n "${PARTS[$l]:-}" ] || { echo "no such language: $l (of $ALL)"; exit 2; }; done
for l in "$@"; do echo "${PARTS[$l]}"; done | xargs -P 3 -L 1 bash /lab/env/install.sh one     # three languages at a time
b=(); for l in "$@"; do b+=(${BUILD[$l]:-}); done
python3 /lab/clients/make.py ${b[@]:-none}
echo "installed: $*"
