require 'faraday'
real|require 'timeout'
plain|response = Faraday.get(ARGV[0])
usual|response = Faraday.new(request: { timeout: 5 }).get(ARGV[0])
real|response = Timeout.timeout(5) { Faraday.get(ARGV[0]) }
puts response.body
after|sleep 8; puts "still alive"
