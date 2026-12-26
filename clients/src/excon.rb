require 'excon'
plain|response = Excon.get(ARGV[0])
usual|response = Excon.get(ARGV[0], connect_timeout: 5, read_timeout: 5)
real|response = Excon.get(ARGV[0], timeout: 5)
puts response.body
after|sleep 8; puts "still alive"
