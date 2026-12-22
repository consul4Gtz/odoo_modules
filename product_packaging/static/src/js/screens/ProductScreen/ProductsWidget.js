odoo.define('product_packaging.ProductsWidget', function(require) {
    'use strict';

    const ProductsWidget = require('point_of_sale.ProductsWidget');
    const Registries = require('point_of_sale.Registries');

    let ProductsWidgetCustom = ProductsWidget =>
        class extends ProductsWidget {
            async loadProductFromDB() {
                if (!this.state.searchWord)
                    return;

                try {
                    const limit = 30;

                    // Subconsulta para obtener plantillas de productos que tengan múltiples códigos de barras
                    const multiBarcodeProductTemplateIds = await this.rpc({
                        model: 'product.multi.barcode',
                        method: 'search_read',
                        args: [['name', 'ilike', this.state.searchWord]], // Busca en el campo 'name' del modelo 'product.multi.barcode'
                        fields: ['product_templ_id'], // Solo necesitamos el campo product_templ_id
                        context: this.env.session.user_context,
                    });

                    // Extraer los IDs de las plantillas de productos
                    const productTemplateIds = multiBarcodeProductTemplateIds.map(item => item.product_templ_id[0]);

                    // Ahora realizamos la búsqueda en product.product incluyendo la búsqueda por múltiples códigos de barras
                    let ProductIds = await this.rpc({
                        model: 'product.product',
                        method: 'search',
                        args: [['&', ['available_in_pos', '=', true], '|', '|', '|',
                            ['name', 'ilike', this.state.searchWord],
                            ['default_code', 'ilike', this.state.searchWord],
                            ['barcode', 'ilike', this.state.searchWord],
                            ['product_tmpl_id', 'in', productTemplateIds] // Agregamos la condición para productos con múltiples códigos de barras
                        ]],
                        context: this.env.session.user_context,
                        kwargs: {
                            offset: this.state.currentOffset,
                            limit: limit,
                        }
                    });

                    if (ProductIds.length) {
                        await this.env.pos._addProducts(ProductIds, false);
                    }
                    this._updateProductList();
                    return ProductIds;
                } catch (error) {
                    const identifiedError = identifyError(error)
                    if (identifiedError instanceof ConnectionLostError || identifiedError instanceof ConnectionAbortedError) {
                        return this.showPopup('OfflineErrorPopup', {
                            title: this.env._t('Network Error'),
                            body: this.env._t("Product is not loaded. Tried loading the product from the server but there is a network error."),
                        });
                    } else {
                        throw error;
                    }
                }
            }
        }

    Registries.Component.extend(ProductsWidget, ProductsWidgetCustom);

    return ProductsWidgetCustom;

});