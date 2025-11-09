import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'

export default function Quotation() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Devis</h2>
        <p className="text-muted-foreground mt-2">
          Calculez des primes individuelles
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Calculateur de prime</CardTitle>
          <CardDescription>
            Obtenez un devis pour un risque individuel
          </CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">
            Interface de devis à implémenter
          </p>
        </CardContent>
      </Card>
    </div>
  )
}
