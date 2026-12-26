require 'net/http'
real|require 'timeout'
plain|puts Net::HTTP.get(URI(ARGV[0]))
usual|uri = URI(ARGV[0]); Net::HTTP.start(uri.host, uri.port, open_timeout: 5, read_timeout: 5) { |http| puts http.get(uri).body }
real|Timeout.timeout(5) { puts Net::HTTP.get(URI(ARGV[0])) }
after|sleep 8; puts "still alive"
