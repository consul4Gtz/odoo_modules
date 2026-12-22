odoo.define('product_packaging.ProductItem', function(require) {
    'use strict';

    const ProductItem = require('point_of_sale.ProductItem');
    const Registries = require('point_of_sale.Registries');

    let ProductItemCustom = ProductItem =>
        class extends ProductItem {
            async handleProductClick(product, price_product){
                if (product.packaging_ids.length > 0) {
                    let price;
                    if (isNaN(price_product)) {

                        let cleanedPrice = price_product.replace(/,/g, '');
                        let numeroExtraido = cleanedPrice.match(/\d+(\.\d+)?/)[0];
                        price = parseFloat(numeroExtraido);
                    } else {
                        price = parseFloat(price_product);
                    }
                    await this.showPopup('ProductPackagingPopup', {
                        product_id: product.id,
                        price_product: price,
                    });
                } else {
                    this.trigger('click-product', product);
                }
            }
//            async productpackagingpopup(product_id, price_product) {
//                await this.showPopup('ProductPackagingPopup', {
//                    product_id: product_id,
//                    price_product: price_product,
//                });
//            }
        };

    Registries.Component.extend(ProductItem, ProductItemCustom);

    return ProductItemCustom;
});

//await this.showPopup('CashMovePopup');