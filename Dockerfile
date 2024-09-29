FROM ubuntu/bind9:latest

COPY ./bind-volumes/named.conf /etc/bind/named.conf

RUN chown -R bind:root /etc/bind