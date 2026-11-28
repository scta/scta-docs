# scta-docs: the built static site in nginx. No Python here: dist/ is built before the image
# (scripts/release.sh), because the build reads scta-theme and local checkouts (scta-api,
# scta-interpretation) that have no GitHub remote yet. A content update is a new image.
# The cluster is x86_64; on an Apple Silicon Mac build with --platform linux/amd64 (release.sh does).
FROM nginx:1.27-alpine

RUN rm -f /etc/nginx/conf.d/default.conf
COPY deploy/nginx.conf /etc/nginx/conf.d/scta-docs.conf
COPY dist/ /usr/share/nginx/html/

EXPOSE 8080
