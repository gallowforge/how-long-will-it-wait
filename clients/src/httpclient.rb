require 'httpclient'
real|require 'timeout'
clnt = HTTPClient.new
usual|clnt.connect_timeout = clnt.receive_timeout = 5
plain|puts clnt.get_content(ARGV[0])
usual|puts clnt.get_content(ARGV[0])
real|Timeout.timeout(5) { puts clnt.get_content(ARGV[0]) }
after|sleep 8; puts "still alive"
