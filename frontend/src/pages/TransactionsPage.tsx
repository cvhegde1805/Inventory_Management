import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Activity } from 'lucide-react';
import { getTransactions } from '@/api/extended';
import { Badge, Card, EmptyState, Spinner } from '@/components/ui';
import { formatDate } from '@/utils/exportCSV';
import type { Transaction } from '@/types/inventory';

const TX_META: Record<string, { label: string; color: 'blue' | 'red' | 'green' | 'yellow' | 'gray' }> = {
  created:      { label: 'Created',      color: 'blue' },
  updated:      { label: 'Updated',      color: 'gray' },
  deleted:      { label: 'Deleted',      color: 'red' },
  stock_in:     { label: 'Stock In ↑',  color: 'green' },
  stock_out:    { label: 'Stock Out ↓', color: 'yellow' },
  price_change: { label: 'Price Change', color: 'gray' },
};

export function TransactionsPage() {
  const [page, setPage] = useState(1);

  const { data, isLoading } = useQuery({
    queryKey: ['transactions', page],
    queryFn: () => getTransactions(page, 25),
  });

  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-xl font-bold text-gray-900">Transaction History</h2>
        <p className="text-sm text-gray-500">Full audit trail of all inventory changes</p>
      </div>

      <Card>
        {isLoading ? (
          <div className="flex items-center justify-center py-20"><Spinner className="w-8 h-8" /></div>
        ) : data?.items.length === 0 ? (
          <EmptyState icon={<Activity className="w-8 h-8" />} title="No transactions yet"
            description="Transactions are created when inventory items are added, updated, or deleted." />
        ) : (
          <>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-gray-200 bg-gray-50">
                    <th className="text-left px-4 py-3 font-semibold text-gray-600">Item</th>
                    <th className="text-left px-4 py-3 font-semibold text-gray-600">Type</th>
                    <th className="text-right px-4 py-3 font-semibold text-gray-600">Qty Before</th>
                    <th className="text-right px-4 py-3 font-semibold text-gray-600">Qty After</th>
                    <th className="text-right px-4 py-3 font-semibold text-gray-600">Change</th>
                    <th className="text-left px-4 py-3 font-semibold text-gray-600">Performed By</th>
                    <th className="text-left px-4 py-3 font-semibold text-gray-600">Date</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {data?.items.map((tx: Transaction) => {
                    const meta = TX_META[tx.transaction_type] ?? { label: tx.transaction_type, color: 'gray' };
                    const change = tx.quantity_change;
                    return (
                      <tr key={tx.id} className="hover:bg-gray-50 transition-colors">
                        <td className="px-4 py-3">
                          <p className="font-medium text-gray-900">{tx.item_name}</p>
                          <p className="text-xs text-gray-500 font-mono">{tx.item_sku}</p>
                        </td>
                        <td className="px-4 py-3"><Badge variant={meta.color}>{meta.label}</Badge></td>
                        <td className="px-4 py-3 text-right text-gray-600">{tx.quantity_before ?? '—'}</td>
                        <td className="px-4 py-3 text-right text-gray-600">{tx.quantity_after ?? '—'}</td>
                        <td className="px-4 py-3 text-right font-semibold">
                          {change == null ? '—' : (
                            <span className={change > 0 ? 'text-green-600' : change < 0 ? 'text-danger-600' : 'text-gray-500'}>
                              {change > 0 ? `+${change}` : change}
                            </span>
                          )}
                        </td>
                        <td className="px-4 py-3 text-gray-600">{tx.performed_by_username}</td>
                        <td className="px-4 py-3 text-gray-500 text-xs">{formatDate(tx.created_at)}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
            {data && data.pages > 1 && (
              <div className="flex items-center justify-between px-4 py-3 border-t border-gray-200">
                <p className="text-sm text-gray-500">Page {data.page} of {data.pages} · {data.total} records</p>
                <div className="flex gap-2">
                  <button onClick={() => setPage(p => p - 1)} disabled={page === 1}
                    className="px-3 py-1.5 text-sm border border-gray-300 rounded-lg disabled:opacity-40 hover:bg-gray-50">
                    Previous
                  </button>
                  <button onClick={() => setPage(p => p + 1)} disabled={page === data.pages}
                    className="px-3 py-1.5 text-sm border border-gray-300 rounded-lg disabled:opacity-40 hover:bg-gray-50">
                    Next
                  </button>
                </div>
              </div>
            )}
          </>
        )}
      </Card>
    </div>
  );
}
