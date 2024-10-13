# Cybersecurity Project - Group 11

- [Cybersecurity Project - Group 11](#cybersecurity-project---group-11)
  - [Problem statement](#problem-statement)
  - [Reference](#reference)
    - [DNS Tunneling Attack](#dns-tunneling-attack)
    - [DNS Poisoning](#dns-poisoning)
    - [DNS Amplification](#dns-amplification)
  - [Documentation of project](#documentation-of-project)
    - [DNS Tunneling Attack](#dns-tunneling-attack-1)
      - [Context/Assumption](#contextassumption)
      - [How it works](#how-it-works)
        - [Target to Server (Flavien Forest own contribution)](#target-to-server-flavien-forest-own-contribution)
        - [Server to Target (Flavien Forest own contribution)](#server-to-target-flavien-forest-own-contribution)
        - [Flow overview (Flavien Forest own contribution)](#flow-overview-flavien-forest-own-contribution)
      - [To go further (Flavien Forest own contribution)](#to-go-further-flavien-forest-own-contribution)
    - [DNS Poisoning](#dns-poisoning-1)
    - [DNS Amplification](#dns-amplification-1)
  - [Documentation on testing the project](#documentation-on-testing-the-project)
    - [Installation](#installation)
    - [DNS Tunneling Attack](#dns-tunneling-attack-2)
    - [DNS Poisoning](#dns-poisoning-2)
    - [DNS Amplification](#dns-amplification-2)

## Problem statement

The purpose of our project is to explore some DNS attacks to clearly understand them, and thus expose vulnerabilities that must be monitored. The DNS is one of the cornerstones of the Internet. Almost every machine uses a DNS server/resolver, even in local infrastructure or in a deep network. The failure of the DNS will lead to quiet unusable entire networks. It can affect people all over the world, as it happened in [2016 with the DDoS attack against DYN](https://en.wikipedia.org/wiki/DDoS_attacks_on_Dyn). DNS is complex, with a specific hierarchy of servers. Many servers are involved in the resolution of one query, and those servers can be held by hackers, as anyone is able to buy and use a domain on the internet for only a few dollars. That is why it is important to identify how a hacker can use the DNS to perform attacks.

## Reference

### DNS Tunneling Attack

- [https://www.paloaltonetworks.com/cyberpedia/what-is-dns-tunneling](https://www.paloaltonetworks.com/cyberpedia/what-is-dns-tunneling)
- [https://hop.extrahop.com/resources/attacks/dns-tunneling/](https://hop.extrahop.com/resources/attacks/dns-tunneling/)

### DNS Poisoning

TODO

### DNS Amplification

TODO

## Documentation of project

### DNS Tunneling Attack

In a few words, this attack is very simple. A hacker used DNS protocol to exfiltrate data from a machine. The data is embedded and hidden in the queries of the DNS protocol. Thus, a hacker can bypass some firewall rules.

#### Context/Assumption

- We suppose that the hacker can execute, or at least upload and start, the malware on the targetted host, regardless of the way he does so.
- We will also assume that the firewall in front of the target is quite restrictive, and that traditional reverse shell for example can't be used. Thus, we will just suppose that the target has access to a DNS resolver, and that this resolver can resolve any domain. In other words, the target is able to send UDP packet to the port 53 of its default resolver, and this resolver is able to answer the query.

#### How it works

The hacker has a DNS server that he controls. For us, this is what we are going to call the [malware server](./dns-tunneling-attack/server/main.py).

This one is responsible for a domain (or a zone). In our case, it will be the zone for the subdomain `dnstunnelingattack.project.local`.

So, in the DNS server of our domain (`project.local`), we delegate the zone `dnstunnelingattack.project.local` to our malware server.

So, when a machine from all over the world wants to resolve information about this zone, the queries will be directed to the DNS server of our domain, that will in turn redirect the queries to our malware server.

This said, when our target asks its resolver about queries concerning the zone `dnstunnelingattack.project.local`, it will reach our malware server.

***Disclaimer: As our domain and infrastructure are local, and because of certain DNS server behaviors that would have forced us to develop a much more complex program to meet its requirements, which concern the network and not cybersecurity, we decided that our client-side malware would contact the malware server responsible for the `dnstunnelingattack.project.local` zone directly, and therefore not go through our domain's DNS server (which is the classic path for DNS resolution). But the attack remains valid in all cases, as soon as the target can contact a resolver that can resolve any domain. In what follows, we continue to explain the attack as if we were in real-life conditions.***

Now, we just have to design the way we will hide data into the DNS queries.

We can act both on the server side, and also on the client side.

Here we describe how we have implemented our basic reverse shell via DNS tunneling, but the principle can be used to do many things, like exfiltrating files, executed predefined scripts, ...

On the server side, we have added what we can call an "admin interface" that the hacker can connect to and execute command on the target.

##### Target to Server (Flavien Forest own contribution)

When the client receives a command, he executes it and encodes the output (error or not) using base64. Then, it sends a DNS query to resolve the IPv4 (query type `A`, for an IPv4 entry) of the next hostname: `<base64 of the command's output>.dnstunneling.project.local`. As the DNS protocol requires a limit of characters in the items of the hostname (but not on the number of items), I can split it into blocks: `<base64 output block1>.<base64 output block2>.dnstunneling.project.local`. Again, as the domain name of the query is `project.local`, the query will be sent to our DNS server, that will send it to our malware server because it concerns the zone `dnstunneling.project.local`. Our malware server just has to reform and decode the query to get the output of the command it asked to execute.

##### Server to Target (Flavien Forest own contribution)

Due to firewall, the server is only able to respond to a query asked by the victim. So, when he gets a query, the hacker can send a command in the response to this query. To do so, I have designed a little "trick" to get rid of the limited size of an IPv4 or IPv6 address. Indeed, I wanted to be able to execute any query on the target, regardless of the size of this command. So, I decide to respond to a query by using a CNAME entry (it is basically an alias of an entry). So, as for the [Target to Server](#target-to-server) communication, I encode the command in one (or many) base64 string, and I add it to our zone name : `<base64 of the command>.dnstunneling.project.local`. I then add another response, that is a random IPv4 where this hostname points to (I can have multiple responses in a single DNS response packet). Here is an example :

If the original query is `aG9zdG5hbWU=.dnstunneling.poject.local`, the response contains two things :
- a first response saying that `aG9zdG5hbWU=.dnstunneling.poject.local` is a CNAME of `<base64 of the command 'aG9zdG5hbWU='='hostname'>.dnstunneling.project.local`
- a second that is a random IPv4 corresponding to `<base64 of the command>.dnstunneling.project.local` (I need it because the DNS protocol is designed the way that the resolver wants an IP when he gets a CNAME entry as response)

Then, the malware running on the target can simply reform and decode the command that the server wants it to execute.

##### Flow overview (Flavien Forest own contribution)

Here I give an example step-by-step of the flow of this attack:
- the hacker starts the malware on the target
- this target sends a "hello" query to the malware server :
  - it is just a query asking for the IPv4 of the hostname `dnstunneling.poject.local`
- the server identify this "hello" query, and thus detects that a new victim is now connected. He responds and asks to execute the command `hostname` to identify the hostname of the target. Again, two response elements in the DNS response :
  - `dnstunneling.poject.local` is a CNAME of `aG9zdG5hbWU=.dnstunneling.poject.local` (base64("hostname") = "aG9zdG5hbWU=")
  - `aG9zdG5hbWU=.dnstunneling.poject.local` has for IPv4 `1.2.3.4`
- the target gets the response, decodes the base64 string, executes the command and forms a query with the response: `<base64 of the output of the hostname command>.dnstunneling.project.local`. The target sends it back to the server.
- the server decodes the query and obtains the hostname. He now asks for the user that is executing the malware on the target.
- the client responds with the user
- the server get the username, and now the hacker can send arbitrary commands using the same principle
... and so on...

#### To go further (Flavien Forest own contribution)

If we do not take into account the detection of the malware execution on the victim, I see right now only one defensive measure that can detect the tunneling attack: DNS packet scanning, for example with IDS/IPS.

This kind of stuff can use AI to detect unusual behavior or requests, or something that is probably not a human legitimate action. But it requires to scan all the DNS packets on the network.

The way I have designed the exfiltration of data, it is very easy to detect it, because of the base64 encoding in the queries. But I have thought of two ways to upgrade this (I assume here that the domain is legitimate, and not something strange like `dnsattack.se`):
- encrypt the data using, for example, a key stored in the malware. This way, IDS/IPS will probably detect it, but can't explicitly identify what is going on
- use a map between the most commonly used subdomains and the base64 encoding. If we use this kind of [list](https://github.com/rbsec/dnscan/blob/master/subdomains-10000.txt), we can map each character of the base64 encoding protocol to a well-kown subdomain, and send them one by one, with a delay between the queries. This way, it could potentially be a real human navigating to a website, discovering subdomains. To my opinion, the scanners will have more difficulty detecting the attack, especially if the queries are delayed by many seconds, or at least IPS/IDS would not be able to assert with the same probability that it is an attack. But his kind of trick requires much time.

We could also use additional DNS packet information, but they would potentially be overwritten by the resolver, depending on its configuration, and the problem remains the same, how to hide data ?

### DNS Poisoning

TODO

### DNS Amplification

TODO

## Documentation on testing the project

### Installation

We use docker to create virtual containers and setup an isolated infrastructure for the purpose of our project.

All you have to do is:
- [install docker](https://docs.docker.com/engine/install/). If you are using Linux, you can use [this script](https://get.docker.com/) to install docker with just one line.
- run `make` to check if docker is correctly installed and create a virtual network for our project

Now, you can start the infrastructure with `docker compose up`. Add `-d` if you want to detach your terminal.

You should now be able to query our DNS server, with `dig project.local @172.23.0.53`. The port `53` is bound, so you can also perform `dig project.local @172.23.0.53`, but you can also add the DNS server in your system and delete the `@` mentioned in the previous command.

Note : We use static IPs and not the embedded docker DNS, that is why we need to first create a network with a specific IP range. If you already have one on your computer using this range, or if you are already using this range, you have to change it, and also change all mentions of IPs in the configuration files.

### DNS Tunneling Attack

Once the containers are running, you can open (at least) two terminals:
- one for connection with the admin interface. You just have to open a TCP connection to port 3000 of your machine, that is bind to the container. (you can perform `nc localhost 3000`)
***Warning: you must close the admin interface with the command `exit`, else the server will crash and you will have to restart it.***
- one for your victim. Again, as our infrastructure is local, the victim must be able to reach any container of the range in order for the attack to work. You can start the malware on your own machine or on another container if you want. To start the malware, just run `python3 malware-client.py`

Now, on the admin interface, you can perform the following commands:
- `list`, to list the connected victims
- `exit`, to close the admin interface (not the server)
- `connect <IP>`, to start a reverse shell with one of the victims that are connected to the server

### DNS Poisoning

TODO

### DNS Amplification

TODO