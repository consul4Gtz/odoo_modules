odoo.define('itshn_bancos_debitos_creditos.report_banc_style', function (require) {
    'use strict';

    var ListRenderer = require('web.ListRenderer');

    ListRenderer.include({
        _renderView: function () {
            var self = this;
            return this._super.apply(this, arguments).then(function () {
                var $thirdColumn = self.$el.find('table.o_account_reports_table td:nth-child(3)');
                var $fourthColumn = self.$el.find('table.o_account_reports_table td:nth-child(4)');
                $thirdColumn.css('text-align', 'left');
                $fourthColumn.css('text-align', 'left');
            });
        },
    });
});