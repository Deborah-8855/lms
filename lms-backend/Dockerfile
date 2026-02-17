FROM php:8.4-fpm

RUN apt-get update && apt-get install -y \
    git unzip libpq-dev libzip-dev \
    && docker-php-ext-install pdo_pgsql zip bcmath \
    && pecl install redis \
    && docker-php-ext-enable redis \
    && rm -rf /var/lib/apt/lists/*

COPY --from=composer:2 /usr/bin/composer /usr/bin/composer

# PHP upload/time limits (make sure this file exists INSIDE lms-backend/docker/php/)
COPY ./docker/php/uploads.ini /usr/local/etc/php/conf.d/uploads.ini

WORKDIR /var/www
CMD ["php-fpm"]
