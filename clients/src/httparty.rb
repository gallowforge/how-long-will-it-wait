require 'httparty'
real|require 'timeout'
plain|response = HTTParty.get(ARGV[0])
usual|response = HTTParty.get(ARGV[0], timeout: 5)
real|response = Timeout.timeout(5) { HTTParty.get(ARGV[0]) }
puts response.body
after|sleep 8; puts "still alive"
