import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'

export default function Backtesting() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Backtesting</h2>
        <p className="text-muted-foreground mt-2">
          Analysez l'impact de votre nouvelle tarification
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Configuration du backtest</CardTitle>
          <CardDescription>
            Comparez les résultats avant/après tarification
          </CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">
            Interface de backtesting à implémenter
          </p>
        </CardContent>
      </Card>
    </div>
  )
}
