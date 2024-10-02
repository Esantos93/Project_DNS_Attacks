from base64 import b64decode

class DNSQuery:
    
    transaction_id : bytes
    flags : bytes
    question_count : bytes
    answer_record_count : bytes
    authority_record_count : bytes
    additional_record_count : bytes
    query_name : str
    query_type : bytes
    query_class : bytes
    
    # size in bytes
    headers_size = 12
    headers_elements_size = [2, 2, 2, 2, 2, 2]
    
    query_size = 4
    query_elements_size = [2, 2]
    
    def __init__(self, content : bytes) -> None:
        headers = content[:DNSQuery.headers_size]
        parsed_headers = self.parse(headers, DNSQuery.headers_elements_size)
        self.transaction_id = parsed_headers[0]
        self.flags = parsed_headers[1]
        self.question_count = parsed_headers[2]
        self.answer_record_count = parsed_headers[3]
        self.authority_record_count = parsed_headers[4]
        self.additional_record_count = parsed_headers[5]
        assert int(self.question_count.hex(), 16) == 1 # by now, just take into account query with one question
        self.query_name, content = self.readQueryName(content[DNSQuery.headers_size:])
        parsed_query = self.parse(content[:DNSQuery.query_size], DNSQuery.query_elements_size)
        self.query_type = parsed_query[0]
        self.query_class = parsed_query[1]
        # don't take into account additionnal information

    def parse(self, tab : bytes, elementssize : list[int]) -> list[bytes]:
        i = 0
        res = []
        for x in elementssize:
            res.append(tab[i : i + x])
            i += x
        return res
    
    def readQueryName(self, content : bytes) -> tuple[str, bytes]:
        next_length = int(hex(content[0]), 16)
        print(next_length)
        res = ''
        while next_length != 0:
            res += content[1 : next_length + 1].decode()
            res += "."
            content = content[next_length + 1:]
            next_length = int(hex(content[0]), 16)
        return res[:len(res) - 1], content[1:]

    def extractPayload(self) -> str:
        return b64decode(self.query_name.split('.')[0]).decode()
    
    def isHelloQuery(self) -> bool:
        return self.query_name == "dnstunnelingattack.project.local" and int(self.query_type.hex(), 16) == 1 and int(self.question_count.hex(), 16) == 1