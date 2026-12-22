/** @odoo-module **/

import { registry } from "@web/core/registry";
import { usePopover } from "@web/core/popover/popover_hook";
import { Component, onWillRender, EventBus } from "@odoo/owl";
import { standardWidgetProps } from "@web/views/widgets/standard_widget_props";



export class widPopover_invoice extends Component {
    static template = "sale_stock_by_warehouse.DetailPopOver_invoice";
}
//ShowWarehouseSaleLineStockProduct
//ProductWarehouseSaleLineStockPopOver -> DetailPopOver


export class StockWidgetInvoice extends Component {
    static components = { Popover: widPopover_invoice };
    static template = "sale_stock_by_warehouse.ShowWarehouseSaleLineStockProducts_invoice";
    static supportedTypes = ["char"];   
    static props = {...standardWidgetProps, name: { type: String, optional: true }};

    setup() {
        //this.bus = new EventBus();
        this.popover = usePopover(this.constructor.components.Popover, { position: "top" });
        this.closePopover = null;
        this.initCalcData();
       /*  onWillRender(() => {
            this.initCalcData();
        }) */
    }

    initCalcData() {
        // calculate data not in record
        const { data } = this.props.record;
        var info = JSON.parse(data.sale_line_stock_widget);
        if (!info) {
         console.log('No hay datos')
         return;
        }
        return info;
    }
    
    //funcion para mostrar el popover y cargar los datos en la plantilla, se llama desde el template con el evento click
    // para invocar los datos el objeto definido en el constructor del popover se llama: ejemplo props.title en la plantilla
    showPopup(ev) {
        //this.updateCalcData();
        const $content = this.initCalcData();
        //console.log($content);
        //console.log($content.title);
        if(!$content){
            return;
        }else{

        this.popover.open(ev.currentTarget,{
            title: $content.title,
            lines: $content,
        });

        }
    }
}

export const stockWidgetinvoice = {
    component: StockWidgetInvoice,
};

// registry.category("view_widgets").add("sale_line_stock_widget_js", StockWidget);
//"fields"
//registry.category("fields").add("sale_line_stock_widget_js", StockWidget);
//.category("fields")

registry.category("fields").add("sale_line_stock_widget_invoice_js", stockWidgetinvoice);



