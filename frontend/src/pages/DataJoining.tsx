import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'

export default function DataJoining() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Jointure des données</h2>
        <p className="text-muted-foreground mt-2">
          Créez votre dataset d'expérience en joignant primes et sinistres
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Configuration de la jointure</CardTitle>
          <CardDescription>
            Sélectionnez les clés de jointure et les datasets
          </CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">
            Interface de jointure à implémenter
          </p>
        </CardContent>
      </Card>
    </div>
  )
}
