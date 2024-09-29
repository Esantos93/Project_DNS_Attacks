# Cybersecurity Project - Group 11

## Installation

We use docker to create virtual containers and setup an isolated infrastructure for the purpose of our project.

All you have to do is:
- [install docker](https://docs.docker.com/engine/install/). If you are using linux, you can use [this script](https://get.docker.com/) to install docker with just one line.
- run `make` to check if docker is correctly installed and create a virtual network for our project

Now, you can start the infrastructure with `docker compose up`. Add `-d` if you want to detach your terminal.

You should now be able to query our DNS server, with `dig project.local @172.23.0.53`. The port `53` is bound, so you can also perform `dig project.local @172.23.0.53`, but you can also add the DNS server in your system and delete the `@` mentioned in the previous command.

Note : We use static IPs and not the embedded docker DNS, that is why we need to first create a network with a specific IP range. If you already have one on your computer using this range, or if you are already using this range, you have to change it, and also change all mentions of IPs in the configuration files.